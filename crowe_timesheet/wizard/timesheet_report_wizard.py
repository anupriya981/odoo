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
from datetime import timedelta
from odoo.exceptions import UserError

class WeeklyTimesheetWizard(models.TransientModel):
    _name = 'weekly.timesheet.report.wizard'
    _description = 'Weekly Timesheet Report Wizard'

    employee_id = fields.Many2one('hr.employee', string='Employee', required=True, default=lambda self: self.env.user.employee_id)
    start_date = fields.Date(string='Start Date', required=True, default=lambda self: fields.Date.today() - timedelta(days=(fields.Date.today().weekday() + 1) % 7))
    end_date = fields.Date(string='End Date', required=True, default=lambda self: fields.Date.today() - timedelta(days=(fields.Date.today().weekday() + 1) % 7) + timedelta(days=6))

    def action_print_pdf(self):
        self.ensure_one()
        if self.end_date < self.start_date:
            raise UserError(_('End Date cannot be earlier than Start Date.'))
        delta = (self.end_date - self.start_date).days + 1
        if delta != 7:
            raise UserError(
                _('Please select exactly 7 days (a full week).\n'
                  'Example: Sunday → Saturday (7 days).')
            )
        data = {
            'employee_id': self.employee_id.id,
            'start_date': self.start_date,
            'end_date': self.end_date,
        }
        return self.env.ref('crowe_timesheet.action_report_weekly_timesheet').report_action(self, data=data)
