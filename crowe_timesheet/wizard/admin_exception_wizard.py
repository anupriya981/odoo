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
from odoo import models, fields
from datetime import timedelta

class AdminExceptionWizard(models.TransientModel):
    _name = 'admin.exception.report.wizard'
    _description = 'Admin Exception Report Wizard'

    manager_id = fields.Many2one('hr.employee', string='Team (Manager)', required=True, domain=[('child_ids', '!=', False)])
    date_from = fields.Date(string='Date From', required=True, default=lambda self: fields.Date.today().replace(month=1, day=1))
    date_to = fields.Date(string='Date To', required=True, default=fields.Date.context_today)

    def action_print_pdf(self):
        self.ensure_one()
        data = {
            'manager_id': self.manager_id.id,
            'date_from': self.date_from,
            'date_to': self.date_to,
        }
        return self.env.ref('crowe_timesheet.action_report_admin_exception').report_action(self, data=data)
