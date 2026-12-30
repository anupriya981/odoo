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
from odoo import models, fields, api, _

class ProjectProfitabilityReportWizard(models.TransientModel):
    _name = 'project.profitability.report.wizard'
    _description = 'Project Profitability Report Wizard'

    project_id = fields.Many2one('project.project', string='Project', required=True)

    def action_print_pdf(self):
        self.ensure_one()
        data = {
            'project_id': self.project_id.id,
        }
        return self.env.ref('crowe_timesheet.action_report_project_profitability').report_action(self, data=data)



