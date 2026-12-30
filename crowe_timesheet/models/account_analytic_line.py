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
from datetime import datetime, time as dt_time
from pytz import timezone
from odoo import api, fields, models
from odoo.tools import float_utils

_logger = logging.getLogger(__name__)


class AccountAnalyticLine(models.Model):

    _inherit = 'account.analytic.line'

    is_client_work = fields.Boolean(
        string='Is Client Work',
        compute='_compute_is_client_work',
        store=True,
    )
    is_autofill_unchargeable = fields.Boolean(
        string='Auto-filled Unchargeable',
        default=False,
        copy=False,
        help='Ticked by the end-of-day cron when it auto-posts the daily shortfall '
             'as Unchargeable/Waste hours. Prevents duplicate entries.',
    )
    required_hours = fields.Float(
        string='Required Hours (day)',
        compute='_compute_required_hours',
        store=True,
        digits=(6, 2),
        help='Expected work hours for this employee on this date, '
             'read from their assigned Working Hours schedule. '
             'Returns 0 on weekends and public holidays.',
    )
    timesheet_category = fields.Selection([
        ('chargeable', 'Chargeable'),
        ('business_development', 'Business Development'),
        ('vacation_leave', 'Annual / Sick Leave'),
        ('other_leave', 'Other Leave'),
        ('unchargeable', 'Unchargeable / Idle Time'),
    ], string='Category', default=False, index=True,
        help='Classification of the time logged:\n'
             '• Chargeable – billable client work\n'
             '• Business Development – pre-sales, proposals\n'
             '• Annual / Sick Leave – approved annual or sick absence (counted as utilized)\n'
             '• Other Leave – other approved absence (not counted as utilized)\n'
             '• Unchargeable / Idle Time – internal, training, etc. ',
    )
    regular_overtime = fields.Float(
        string='Regular Overtime',
        compute='_compute_day_hours',
        store=True,
        digits=(6, 2),
        help='Extra work on workdays (exceeding 8 hours daily).',
    )
    special_overtime = fields.Float(
        string='Special Overtime',
        compute='_compute_day_hours',
        store=True,
        digits=(6, 2),
        help='Work performed on holidays or weekends.',
    )

    # Compute – required_hours
    @api.depends('employee_id', 'date', 'employee_id.resource_calendar_id')
    def _compute_required_hours(self):
        """
           Compute the expected working hours for each timesheet line based on the
            employee's working schedule.

            - Returns 0.0 if the employee or date is missing.
            - Returns 0.0 for weekends and public holidays.
            - Otherwise, retrieves the required working hours from the employee's
              resource calendar.
           """
        for line in self:
            if not line.employee_id or not line.date:
                line.required_hours = 0.0
                continue
            line.required_hours = self._get_required_hours_for(
                line.employee_id, line.date
            )

    @api.model
    def _get_required_hours_for(self, employee, target_date):
        """
        Returns the expected work hours for *employee* on *target_date*.
        This method uses Odoo's internal calendar API to calculate working
        hours while considering:
        - Employee working schedule (resource calendar)
        - Public holidays
        - Approved leaves

        Returns:
        float: Number of expected working hours (rounded to 2 decimals).
               Returns 0.0 if no working schedule is defined or if it is
               a non-working day.
        """
        calendar = employee.resource_calendar_id
        if not calendar:
            _logger.debug(
                'Employee %s has no working schedule – required_hours = 0',
                employee.name,
            )
            return 0.0
        tz = timezone(employee.resource_id.tz or calendar.tz or "UTC")
        day_start = tz.localize(datetime.combine(target_date, dt_time.min))
        day_end = tz.localize(datetime.combine(target_date, dt_time.max))
        work_data = employee.get_work_days_data(
            day_start, day_end,
            calendar=calendar
        )
        return round(work_data.get('hours', 0.0), 2)

    @api.model
    def _is_special_overtime_day(self, employee, target_date):
        """
        Determine whether a given date qualifies as a special overtime day.
        A day is considered a special overtime day if:
        - It is a weekend (no attendance defined in calendar), OR
        - It is a public holiday (resource calendar leaves), OR
        - It exists in custom holiday models, OR
        - The employee has approved leave on that date.
        """
        calendar = employee.resource_calendar_id
        if not calendar:
            return False
        day_of_week = str(target_date.weekday())
        attendances = calendar.attendance_ids.filtered(lambda a: a.dayofweek == day_of_week)
        if not attendances:
            return True
        dt_from = datetime.combine(target_date, dt_time.min)
        dt_to = datetime.combine(target_date, dt_time.max)
        leaves = self.env['resource.calendar.leaves'].search([
            '|', ('calendar_id', '=', calendar.id), ('calendar_id', '=', False),
            ('date_from', '<=', fields.Datetime.to_string(dt_to)),
            ('date_to', '>=', fields.Datetime.to_string(dt_from)),
        ])
        if leaves:
            return True
        for model_name in ['hr.public.holiday', 'hr.holidays.public']:
            if model_name in self.env:
                # Most custom holiday models have at least a 'date' field
                try:
                    holiday = self.env[model_name].search([('date', '=', target_date)])
                    if holiday:
                        return True
                except:
                    pass
        hr_leaves = self.env['hr.leave'].search([
            ('employee_id', '=', employee.id),
            ('state', '=', 'validate'),
            ('date_from', '<=', fields.Datetime.to_string(dt_to)),
            ('date_to', '>=', fields.Datetime.to_string(dt_from)),
        ])
        if hr_leaves:
            return True
        return False

    @api.depends('employee_id', 'date', 'unit_amount','project_id',)
    def _compute_day_hours(self):
        """Compute daily timesheet metrics for each record."""
        pairs = {
            (line.employee_id.id, line.date)
            for line in self
            if line.employee_id and line.date
        }
        totals = {}
        for emp_id, d in pairs:
            domain = [
                ('employee_id', '=', emp_id),
                ('date', '=', d),
                ('project_id', '!=', False),
            ]
            result = self.env['account.analytic.line'].read_group(
                domain,
                fields=['unit_amount:sum'],
                groupby=[],
            )
            total = result[0]['unit_amount'] if result and result[0]['unit_amount'] else 0.0
            totals[(emp_id, d)] = total
        for line in self:
            if not line.employee_id or not line.date:
                line.regular_overtime = 0.0
                line.special_overtime = 0.0
                continue
            total = totals.get((line.employee_id.id, line.date), 0.0)
            required = line.required_hours or 0.0
            if self._is_special_overtime_day(line.employee_id, line.date):
                line.special_overtime = line.unit_amount
                line.regular_overtime = 0.0
            else:
                line.special_overtime = 0.0
                if total > required + 0.009:
                    overtime_ratio = (total - required) / total
                    line.regular_overtime = round(line.unit_amount * overtime_ratio, 2)
                else:
                    line.regular_overtime = 0.0

    @api.depends('project_id', 'project_id.partner_id')
    def _compute_is_client_work(self):
        """Identify whether the timesheet entry is client-related.
            A timesheet is considered client work if its project is linked
            to a customer (partner).
            """
        for line in self:
            line.is_client_work = bool(line.project_id.partner_id)

    @api.onchange('project_id')
    def onchange_project_id_category(self):
        """
        Automatically assign timesheet category based on selected project.
        - If the project is linked to a client → set category to 'chargeable'.
        - If the project has no client (internal/admin project) →
          default category to 'unchargeable', unless already set.

        This method runs only in the UI (onchange event).
        """
        if self.project_id:
            if self.project_id.partner_id:
                self.timesheet_category = 'chargeable'
            else:
                if not self.timesheet_category or self.timesheet_category == 'chargeable':
                    self.timesheet_category = 'unchargeable'

    @api.model
    def _adjust_shortfall_line(self, employee, target_date):
        """
        Calculate daily shortfall and manage the corresponding auto-generated
        unchargeable timesheet entry.

        - Skips future dates and conditionally skips today unless triggered via context
        - Retrieves configured project and task for auto entries
        - Computes required hours based on employee schedule
        - Removes auto entry on non-working days
         Deletes auto entry if no shortfall or conditions are not met
        - Ensures project and task names remain consistent

        Auto entries are marked with `is_autofill_unchargeable = True`.
        """
        today = fields.Date.today()
        if not target_date or target_date > today:
            return
        if target_date == today and not self.env.context.get('allow_today_autofill'):
            existing_today = self.search_count([
                ('employee_id', '=', employee.id),
                ('date', '=', target_date),
                ('is_autofill_unchargeable', '=', True)
            ])
            if not existing_today:
                return
        ICP = self.env['ir.config_parameter'].sudo()
        project_id = int(ICP.get_param('timesheet_autofill.unchargeable_project_id', 0))
        task = self.env['project.task'].browse(int(ICP.get_param('timesheet_autofill.unchargeable_task_id', 0)))
        project = self.env['project.project'].browse(project_id)
        # task = self.env['project.task'].browse(task_id)
        if not project.exists() or not task.exists():
            return
        if project.name != 'Admin Timesheets' or project.partner_id:
            project.sudo().write({
                'name': 'Admin Timesheets',
                'partner_id': False,
            })
        required = self._get_required_hours_for(employee, target_date)
        if required <= 0:
            existing = self.search([
                ('employee_id', '=', employee.id),
                ('date', '=', target_date),
                ('is_autofill_unchargeable', '=', True)
            ])
            existing.sudo().unlink()
            return
        result = self.read_group(
            domain=[
                ('employee_id', '=', employee.id),
                ('date', '=', target_date),
                ('project_id', '!=', False),
                ('is_autofill_unchargeable', '=', False),
            ],
            fields=['unit_amount:sum'],
            groupby=[],
        )
        logged = result[0]['unit_amount'] if result and result[0]['unit_amount'] else 0.0
        shortfall = max(0.0, round(required - logged, 2))
        if task.name != 'Training / Unchargeable tasks':
            task.sudo().write({'name': 'Training / Unchargeable tasks'})
        existing = self.search([
            ('employee_id', '=', employee.id),
            ('date', '=', target_date),
            ('is_autofill_unchargeable', '=', True)
        ], limit=1)
        if logged > 0.009 and shortfall > 0.009:
            if existing:
                if not float_utils.float_is_zero(existing.unit_amount - shortfall, precision_digits=2):
                    existing.sudo().write({'unit_amount': shortfall})
            else:
                self.with_context(skip_shortfall_adjust=True).sudo().create({
                    'employee_id': employee.id,
                    'user_id': employee.user_id.id,
                    'date': target_date,
                    'project_id': project.id,
                    'task_id': task.id,
                    'unit_amount': shortfall,
                    'timesheet_category': 'unchargeable',
                    'name': ('[Auto] Training/Internal'),
                    'is_autofill_unchargeable': True,
                })
        else:
            if existing:
                existing.sudo().unlink()

    def write(self, vals):
        """
           Override write method to maintain shortfall consistency.

           After updating timesheet records, this method:
           - Tracks affected employee/date combinations
           - Recalculates and adjusts auto-generated shortfall entries
             using `_adjust_shortfall_line`
           Safeguards:
           - Prevents recursion using context flag `skip_shortfall_adjust`
           - Ensures both manual and auto-generated lines remain balanced
           """
        old_pairs = {
            (record.employee_id, record.date)
            for record in self
            if record.employee_id and record.date and not record.is_autofill_unchargeable
        }
        auto_pairs = {
            (record.employee_id, record.date)
            for record in self
            if record.employee_id and record.date and record.is_autofill_unchargeable
        }
        result = super().write(vals)
        if not self.env.context.get('skip_shortfall_adjust'):
            new_pairs = {
                (record.employee_id, record.date)
                for record in self
                if record.employee_id and record.date and not record.is_autofill_unchargeable
            }
            for employee, target_date in old_pairs | new_pairs | auto_pairs:
                if not employee or not target_date:
                    continue
                existing = self.search([
                    ('employee_id', '=', employee.id),
                    ('date', '=', target_date),
                    ('is_autofill_unchargeable', '=', True),
                ], limit=1)
                if existing:
                    self._adjust_shortfall_line(employee, target_date)
        return result
