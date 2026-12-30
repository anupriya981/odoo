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
from odoo import models, api
from datetime import datetime, timedelta, time
import pytz

class WeeklyTimesheetReport(models.AbstractModel):
    _name = 'report.crowe_timesheet.report_weekly_timesheet_template'
    _description = 'Employee Timesheet Report'

    @api.model
    def _get_report_values(self, docids, data=None):
        employee_id = data.get('employee_id')
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        employee = self.env['hr.employee'].browse(employee_id)
        # Convert string dates to date objects if needed
        if isinstance(start_date, str):
            start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
        if isinstance(end_date, str):
            end_date = datetime.strptime(end_date, '%Y-%m-%d').date()

        timesheets = self.env['account.analytic.line'].sudo().search([
            ('employee_id', '=', employee_id),
            ('date', '>=', start_date),
            ('date', '<=', end_date),
            ('project_id', '!=', False)
        ], order='date asc')
        chargeable_rows = {}
        leave_rows = {}
        other_rows = {}
        days_range = [start_date + timedelta(days=i) for i in range(7)]

        def get_row_category(line):
            proj_name = (line.project_id.name or '').lower()
            task_name = (line.task_id.name or '').lower()
            leave_keywords = ['leave', 'time off', 'timeoff', 'time-off']
            if any(kw in proj_name for kw in leave_keywords) or \
                    any(kw in task_name for kw in leave_keywords):
                return 'leave'
            if line.is_autofill_unchargeable or 'unchargeable' in proj_name or 'unchargeable' in task_name:
                return 'admin_idle' # Separate row for idle time
            if 'business development' in proj_name or 'business development' in task_name:
                return 'admin_bd' # Separate row for BD
            if not line.project_id.partner_id:
                return 'admin_other' # Other internal tasks
            return 'chargeable'
        daily_regular_ot = [0.0] * 7
        daily_special_ot = [0.0] * 7
        daily_basic = [0.0] * 7
        daily_unchargeable = [0.0] * 7

        for line in timesheets:
            cat = get_row_category(line)
            key = (line.project_id, line.project_id.partner_id, line.task_id)
            day_idx = (line.date - start_date).days
            if day_idx < 0 or day_idx > 6:
                continue
            target_dict = None
            if cat == 'chargeable':
                target_dict = chargeable_rows
            elif cat == 'leave':
                target_dict = leave_rows
            else:
                target_dict = other_rows
            if key not in target_dict:
                target_dict[key] = [0.0] * 7
            target_dict[key][day_idx] += line.unit_amount
            if cat == 'admin_idle':
                daily_unchargeable[day_idx] += line.unit_amount
            # 1. Check if the day is a holiday
            is_holiday = line._is_special_overtime_day(line.employee_id, line.date)
            # calculate total working hr of a day
            day_total = sum(timesheets.filtered(lambda l:l.date == line.date).mapped("unit_amount"))
            date = line.date
            weekday = str(date.weekday())
            required_hours = sum(
                att.hour_to - att.hour_from
                for att in employee.resource_calendar_id.attendance_ids
                if att.dayofweek == weekday
            )
            required = required_hours or 0.0
            if is_holiday:
                if cat != 'leave':
                    daily_special_ot[day_idx] += line.unit_amount
            else:
                if day_total > required:
                    regular_over_time = max(day_total - required, 0.0)
                    daily_regular_ot[day_idx] = regular_over_time
        daily_totals = [0.0] * 7
        for i in range(7):
            day_logged = sum(chargeable_rows[k][i] for k in chargeable_rows) + \
                         sum(leave_rows[k][i] for k in leave_rows) + \
                         sum(other_rows[k][i] for k in other_rows)
            daily_totals[i] = day_logged
            daily_basic[i] = day_logged - daily_regular_ot[i] - daily_special_ot[i]
        total_week_hours = sum(daily_totals)
        total_regular_ot = sum(daily_regular_ot)
        total_special_ot = sum(daily_special_ot)
        calendar = employee.resource_calendar_id or employee.company_id.resource_calendar_id
        if calendar:
            total_basic_hours = sum(daily_totals)
        total_unchargeable_hours = sum(daily_unchargeable)
        total_basic_hours = max(total_basic_hours - total_unchargeable_hours - total_regular_ot - total_special_ot, 0.0)
        return {
            'doc_ids': docids,
            'doc_model': 'weekly.timesheet.report.wizard',
            'data': data,
            'employee': employee,
            'week_nr': start_date.isocalendar()[1],
            'start_date': start_date,
            'end_date': end_date,
            'chargeable_rows': chargeable_rows,
            'leave_rows': leave_rows,
            'other_rows': other_rows,
            'daily_totals': daily_totals,
            'daily_regular_ot': daily_regular_ot,
            'daily_special_ot': daily_special_ot,
            'total_unchargeable_hours': sum(daily_unchargeable),
            'total_week_hours': total_week_hours,
            'total_regular_ot': total_regular_ot,
            'total_special_ot': total_special_ot,
            'basic_hours': total_basic_hours,
            'overtime': total_regular_ot + total_special_ot,
        }
