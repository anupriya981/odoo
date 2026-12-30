# -- coding: utf-8 --
#############################################################################
#
#    Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2026-TODAY Cybrosys Technologies(<https://www.cybrosys.com>)
#    Author: Cybrosys Techno Solutions(<https://www.cybrosys.com>)
#
#    You can modify it under the terms of the GNU AFFERO
#    GENERAL PUBLIC LICENSE (AGPL v3), Version 3.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU AFFERO GENERAL PUBLIC LICENSE (AGPL v3) for more details.
#
#    You should have received a copy of the GNU AFFERO GENERAL PUBLIC LICENSE
#    (AGPL v3) along with this program.
#    If not, see <http://www.gnu.org/licenses/>.
#
#############################################################################
import logging
from datetime import date, timedelta, datetime, time as dt_time
from pytz import timezone
from odoo import api, fields, models, _
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)


class HrTimesheetAutofill(models.AbstractModel):
    """
    Service model to automate filling of unchargeable timesheet hours.

    Handles weekly and manual processing to ensure employees meet
    required working hours by triggering shortfall adjustment logic.
    """
    _name = 'hr.timesheet.autofill'
    _description = 'Timesheet Autofill – Unchargeable Hours Cron Service'


    @api.model
    def cron_fill_unchargeable_hours(self):
        """Run weekly autofill process via cron.

        - Executes every Sunday
        - Processes the previous week (Sunday → today)
        - Calls `_process_date` for each day
        - Allows autofill for current day via context
        """
        today = date.today()
        days_since_sunday = (today.weekday() + 1) % 7
        if days_since_sunday == 0:
            days_since_sunday = 7
        start_date = today - timedelta(days=days_since_sunday)
        curr = start_date
        while curr <= today:
            self.with_context(allow_today_autofill=True)._process_date(curr)
            curr += timedelta(days=1)

    @api.model
    def fill_unchargeable_for_date(self, target_date):
        """
        Manually trigger autofill for a specific date.
        - Accepts date object or 'YYYY-MM-DD' string
        - Useful for backfilling or corrections
        """
        if isinstance(target_date, str):
            target_date = fields.Date.from_string(target_date)
        self._process_date(target_date)

    @api.model
    def _process_date(self, target_date):
        """
        Process timesheet autofill for all active employees on a given date.
        - Skips non-working days (required hours = 0)
        - Computes required hours from employee schedule
        - Delegates shortfall handling to timesheet logic
        - Ensures consistent creation/update of autofill entries
        """
        self._resolve_unchargeable_project_task()
        employees = self.env['hr.employee'].search([
            ('active', '=', True),
            ('employee_type', 'in', ['employee', 'student', 'trainee', 'contractor', 'freelance']),
        ])
        created = 0
        for employee in employees:
            try:
                required = self._required_hours(employee, target_date)
            except Exception as exc:
                _logger.warning(
                    'Autofill: failed to read schedule for %s on %s – %s',
                    employee.name, target_date, exc,
                )
                continue
            if required <= 0:
                continue
            self.env['account.analytic.line']._adjust_shortfall_line(employee, target_date)
            created += 1
        _logger.info(
            'Timesheet Autofill %s done | processed=%d',
            target_date, len(employees),
        )

    @api.model
    def _required_hours(self, employee, target_date):
        """
        Compute expected working hours for an employee on a given date.
        - Uses employee's resource calendar
        - Considers weekends, holidays, and leaves
        - Returns 0 for non-working days
        """
        calendar = employee.resource_calendar_id
        if not calendar:
            _logger.debug('Employee %s: no calendar assigned.', employee.name)
            return 0.0
        resource = employee.resource_id
        tz_name  = resource.tz or calendar.tz or 'UTC'
        tz_obj   = timezone(tz_name)
        day_start = tz_obj.localize(datetime.combine(target_date, dt_time.min))
        day_end   = tz_obj.localize(datetime.combine(target_date, dt_time.max))
        work_data = employee.get_work_days_data(
            day_start, day_end,
            calendar=calendar
        )
        return round(work_data.get('hours', 0.0), 2)

    @api.model
    def _resolve_unchargeable_project_task(self):
        """Fetch configured project and task for unchargeable entries.
        - Reads system parameters
        - Validates existence of project and task
        - Raises error if not configured"""
        ICP = self.env['ir.config_parameter'].sudo()
        project_id = int(ICP.get_param('timesheet_autofill.unchargeable_project_id', 0))
        task_id    = int(ICP.get_param('timesheet_autofill.unchargeable_task_id', 0))
        project = self.env['project.project'].browse(project_id)
        task    = self.env['project.task'].browse(task_id)
        if not project.exists():
            raise UserError(_(
                'Timesheet Autofill: Unchargeable project not configured.\n'
                'Go to Settings → Technical → System Parameters and set:\n'
                'timesheet_autofill.unchargeable_project_id'
            ))
        if not task.exists():
            raise UserError(_(
                'Timesheet Autofill: Unchargeable task not configured.\n'
                'Go to Settings → Technical → System Parameters and set:\n'
                'timesheet_autofill.unchargeable_task_id'
            ))
        return project, task
