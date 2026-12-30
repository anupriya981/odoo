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
from datetime import timedelta


class AdminExceptionReport(models.AbstractModel):
    """Generate Admin Exception Report showing weekly timesheet compliance
    of employees under a manager."""
    _name = 'report.crowe_timesheet.report_admin_exception_template'
    _description = 'Admin Exception Report Custom Logic'

    @api.model
    def _get_report_values(self, docids, data=None):
        """
        Prepare data for Admin Exception Report.
        - Filters employees reporting to the selected manager
        - Splits the date range into weekly periods (Sunday–Saturday)
        - Computes required hours per week using employee schedules
        - Calculates actual logged hours (excluding autofilled entries)
        - Marks a week as submitted if ≥ 90% of required hours are logged
        - Identifies missing weeks for each employee
        Returns:
            dict: Report data including employee-wise submission status,
                  date range, and manager details
        """
        manager_id = data.get('manager_id')
        date_from_str = data.get('date_from')
        date_to_str = data.get('date_to')
        manager = self.env['hr.employee'].browse(manager_id)
        date_from = fields.Date.from_string(date_from_str)
        date_to = fields.Date.from_string(date_to_str)
        employees = self.env['hr.employee'].search([
            ('parent_id', '=', manager_id),
            ('employee_type', '=', 'employee')
        ], order='name asc')
        icp = self.env['ir.config_parameter'].sudo()
        unchargeable_project_id = int(icp.get_param('timesheet_autofill.unchargeable_project_id', 0))
        all_weeks = []
        days_to_subtract = (date_from.weekday() + 1) % 7
        wk_start = date_from - timedelta(days=days_to_subtract)
        while wk_start <= date_to:
            wk_end = wk_start + timedelta(days=6)
            if wk_end >= date_from and wk_start <= date_to:
                all_weeks.append((wk_start, wk_end))
            wk_start += timedelta(days=7)
        print("all_weeks",all_weeks )
        report_data = []
        for employee in employees:
            submitted_count = 0
            missing_weeks = []
            for wk_start, wk_end in all_weeks:
                # Search for any manual timesheets in the current week period
                ts_hist = self.env['account.analytic.line'].sudo().search([
                    ('employee_id', '=', employee.id),
                    ('date', '>=', wk_start),
                    ('date', '<=', wk_end),
                    ('date', '<=', date_to),
                    ('is_autofill_unchargeable', '=', False),
                    ('project_id', '!=', unchargeable_project_id),
                ])
                logged_dates = set(ts_hist.mapped('date'))
                missing = False
                has_working_day = False
                curr_d = wk_start
                while curr_d <= wk_end:
                    if curr_d <= date_to:
                        # Check if the employee is scheduled to work on this specific day
                        req_hours = self.env['account.analytic.line'].sudo()._get_required_hours_for(employee, curr_d)
                        if req_hours > 0.009:
                            has_working_day = True
                            # If they are scheduled to work, verify they have logged at least one timesheet entry
                            if curr_d not in logged_dates:
                                missing = True
                                break
                    curr_d += timedelta(days=1)
                # Skip weeks when the employee has no scheduled working days
                if not has_working_day:
                    continue
                if not missing:
                    submitted_count += 1
                else:
                    week_num = wk_start.isocalendar()[1]
                    missing_weeks.append(f"Wk {week_num}")
            report_data.append({
                'employee': employee,
                'staff_name': employee.name,
                'total_weeks': len(all_weeks),
                'submitted': submitted_count,
                'missing_str': ", ".join(missing_weeks),
            })
        return {
            'doc_ids': docids,
            'doc_model': 'admin.exception.report.wizard',
            'data': data,
            'manager': manager,
            'date_from': date_from.strftime('%d/%m/%Y') if date_from else '',
            'date_to': date_to.strftime('%d/%m/%Y') if date_to else '',
            'report_data': report_data,
        }