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

class ProjectInherit(models.Model):
    """Extend project to compute total invoiced amount based on analytic account distribution."""
    _inherit = 'project.project'

    @api.depends('invoice_count')
    def _compute_total_invoiced(self):
        """Compute total invoiced amount for the project using analytic distribution."""
        for rec in self:
            total_invoiced = 0.0
            if rec.analytic_account_id:
                self.env.cr.execute("""
                    SELECT aml.price_subtotal, aml.analytic_distribution
                    FROM account_move_line aml
                    JOIN account_move am ON am.id = aml.move_id
                    WHERE am.move_type IN ('out_invoice', 'out_refund')
                      AND am.state = 'posted'
                      AND aml.analytic_distribution ? %s
                """, [str(rec.analytic_account_id.id)])
                rows = self.env.cr.dictfetchall()
                for row in rows:
                    dist = row['analytic_distribution']
                    pct = float(dist.get(str(rec.analytic_account_id.id), 0))
                    total_invoiced += row['price_subtotal'] * (pct / 100.0)
            rec.total_invoiced = total_invoiced
