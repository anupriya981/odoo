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
from odoo import models, api, fields
from collections import defaultdict
from dateutil.relativedelta import relativedelta, MO
from datetime import timedelta


class StaffUtilizationReport(models.AbstractModel):
    _name = 'report.crowe_timesheet.report_staff_utilization_template'
    _description = 'Staff Utilization Report Logic'

    @api.model
    def _get_report_values(self, docids, data=None):
        """
        Compute staff utilization report.
        - Groups timesheet hours by manager and employee
        - Categorizes hours (chargeable, business dev, leave, unchargeable)
        - Aggregates data for week, month, and YTD
        - Calculates utilization % based on productive vs total hours
        """
        end_date_str = data.get('end_date')
        if end_date_str:
            end_date = fields.Date.from_string(end_date_str)
        else:
            end_date = fields.Date.today()
        manager = self.env['hr.employee'].browse(data.get('manager_id'))
        calendar = manager.resource_calendar_id
        week_start_day = int(calendar.week_start_day)
        days_diff = (end_date.weekday() - week_start_day) % 7
        week_start = end_date - timedelta(days=days_diff)
        month_start = end_date.replace(day=1)
        ytd_start = end_date.replace(month=1, day=1)
        start_date = min(week_start, month_start, ytd_start)
        timesheet_domain = [
            ('date', '>=', start_date),
            ('date', '<=', end_date),
            ('employee_id', '!=', False),
            ('project_id', '!=', False),
        ]
        manager_id = data.get('manager_id')
        if manager_id:
            timesheet_domain.append(('employee_id.parent_id', '=', manager_id))
        timesheets = self.env['account.analytic.line'].sudo().search(timesheet_domain)
        ICP = self.env['ir.config_parameter'].sudo()
        admin_project_id = int(ICP.get_param('timesheet_autofill.unchargeable_project_id', 0))
        # Buckets: chargeable, bus_dev, vacation (Annual/Sick), other_leave, unchargeable
        empty_period = lambda: {
            'chargeable': 0.0,
            'bus_dev': 0.0,
            'vacation': 0.0,
            'other_leave': 0.0,
            'unchargeable': 0.0,
        }
        report_data = defaultdict(lambda: defaultdict(lambda: {
            'week': empty_period(),
            'month': empty_period(),
            'ytd': empty_period(),
        }))
        for ts in timesheets:
            manager = ts.employee_id.parent_id.name or 'No Manager'
            employee = ts.employee_id.name
            hours = ts.unit_amount
            if ts.holiday_id:
                leave_name = ts.holiday_id.holiday_status_id
                if self.env.ref('hr_holidays.holiday_status_sl').id == leave_name.id or leave_name.is_annual_leave:
                    cat_key = 'vacation'
                else:
                    cat_key = 'other_leave'
            elif ts.is_client_work:
                cat_key = 'chargeable'
            elif admin_project_id and ts.project_id.id == admin_project_id:
                cat = ts.timesheet_category
                if cat == 'chargeable':
                    cat_key = 'chargeable'
                elif cat == 'business_development':
                    cat_key = 'bus_dev'
                elif cat == 'vacation_leave':
                    cat_key = 'vacation'
                elif cat == 'other_leave':
                    cat_key = 'other_leave'
                else:
                    cat_key = 'unchargeable'
            else:
                cat = ts.timesheet_category
                if cat == 'chargeable':
                    cat_key = 'chargeable'
                elif cat == 'business_development':
                    cat_key = 'bus_dev'
                elif cat == 'vacation_leave':
                    cat_key = 'vacation'
                elif cat == 'other_leave':
                    cat_key = 'other_leave'
                else:
                    cat_key = 'unchargeable'
            if ts.date >= week_start:
                report_data[manager][employee]['week'][cat_key] += hours
            if ts.date >= month_start:
                report_data[manager][employee]['month'][cat_key] += hours
            if ts.date >= ytd_start:
                report_data[manager][employee]['ytd'][cat_key] += hours
        final_data = []
        for manager, employees in report_data.items():
            emp_list = []
            for emp_name, periods in employees.items():
                row = {'name': emp_name}
                for period_name, vals in periods.items():
                    numerator = vals['chargeable'] + vals['bus_dev']
                    denominator = numerator + vals['vacation'] + vals['unchargeable'] + vals['other_leave']
                    util = numerator / denominator * 100.0 if denominator > 0 else 0.0
                    row[period_name] = {
                        'chargeable': vals['chargeable'],
                        'bus_dev': vals['bus_dev'],
                        'vacation': vals['vacation'],
                        'other_leave': vals['other_leave'],
                        'unchargeable': vals['unchargeable'],
                        'utilization': (util),
                    }
                emp_list.append(row)
            final_data.append({
                'manager': manager,
                'employees': emp_list,
            })
        return {
            'doc_ids': docids,
            'doc_model': 'staff.utilization.report.wizard',
            'data': data,
            'end_date': end_date,
            'report_data': final_data,
        }

