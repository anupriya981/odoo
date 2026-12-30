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
from odoo import models, fields, _
from odoo.exceptions import ValidationError

class StaffUtilizationReportWizard(models.TransientModel):
    _name = 'staff.utilization.report.wizard'
    _description = 'Staff Utilization Report Wizard'

    end_date = fields.Date(
        string='End Date',
        default=lambda self: fields.Date.context_today(self),
        help='The report will calculate Week, Month, and YTD statistics ending on this date.'
    )
    manager_id = fields.Many2one(
        'hr.employee',domain=[('child_ids', '!=', False)],
        string='Manager / Team',
        required=True,
        help='Optional: Filter the report for a specific manager\'s team.'
    )

    def action_print_report(self):
        self.ensure_one()
        end_date = self.end_date or fields.Date.context_today(self)
        domain = [
            ('date', '>=', end_date.replace(month=1, day=1)),
            ('date', '<=', end_date),
            ('employee_id', '!=', False),
            ('project_id', '!=', False),
            ('employee_id.parent_id', '=', self.manager_id.id),
        ]
        if not self.env['account.analytic.line'].sudo().search_count(domain):
            raise ValidationError(_("No records found for %s in the current year (%s).") % (self.manager_id.name, end_date.year))
        data = {
            'end_date': self.end_date,
            'manager_id': self.manager_id.id if self.manager_id else False,
        }
        return self.env.ref('crowe_timesheet.action_report_staff_utilization').report_action(self, data=data)
