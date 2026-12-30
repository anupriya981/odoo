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
from collections import defaultdict


class ProjectProfitabilityReport(models.AbstractModel):
    """
    Generate detailed project profitability report including costs,
    invoiced revenue, and profit analysis.
    """
    _name = 'report.crowe_timesheet.report_project_profitability_template'
    _description = 'Project Profitability Report'

    @api.model
    def _get_report_values(self, docids, data=None):
        """
        Compute project profitability details.
        - Calculates staff cost from timesheets
        - Adds indirect (25%), outsourced, and direct costs
        - Fetches invoiced amount using analytic distribution
        - Computes total cost, profit, and profit %
        - Determines task code (ADV, ESG, EA)
        """
        project_id = data.get('project_id')
        project = self.env['project.project'].browse(project_id)
        timesheet_domain = [
            ('project_id', '=', project.id),
            ('employee_id', '!=', False),
            ('is_autofill_unchargeable', '=', False)
        ]
        timesheets = self.env['account.analytic.line'].sudo().search(timesheet_domain)
        staff_data = defaultdict(lambda: {'hours': 0.0, 'cost': 0.0})
        total_staff_cost = 0.0
        for ts in timesheets:
            rate = getattr(ts.employee_id.job_id, 'minimum_cost', 0.0)
            line_cost = ts.unit_amount * rate
            staff_data[ts.employee_id.name]['hours'] += ts.unit_amount
            staff_data[ts.employee_id.name]['cost'] += line_cost
            total_staff_cost += line_cost
        staff_list = [{'name': name, 'hours': vals['hours'], 'cost': vals['cost']}
                      for name, vals in staff_data.items()]
        indirect_cost = total_staff_cost * 0.25
        analytic_id = project.analytic_account_id.id
        expenses = self.env['account.analytic.line'].sudo().search([
            ('account_id', '=', analytic_id),
            ('employee_id', '=', False)
        ]) if analytic_id else self.env['account.analytic.line']
        outsourced_items = []
        direct_items = []
        total_outsourced = 0.0
        total_direct = 0.0
        for exp in expenses:
            exp_name = (exp.name or '').lower()
            prod_name = (exp.product_id.name or '').lower()
            # Analytic amounts for costs are usually negative in Odoo
            amount = abs(exp.amount)
            item = {
                'name': exp.name or exp.product_id.name or 'Expense',
                'cost': amount,
                'vendor': exp.partner_id.name if exp.partner_id else '-'
            }

            if 'outsourced' in exp_name or 'outsourced' in prod_name:
                outsourced_items.append(item)
                total_outsourced += amount
            else:
                direct_items.append(item)
                total_direct += amount
        analytic_id = project.analytic_account_id.id
        invoice_line_ids = []
        if analytic_id:
            self.env.cr.execute("""
                SELECT aml.id
                FROM account_move_line aml
                JOIN account_move am ON am.id = aml.move_id
                WHERE am.move_type IN ('out_invoice', 'out_refund')
                  AND am.state = 'posted'
                  AND (
                      aml.analytic_distribution ? %s
                  )
            """, [str(analytic_id)])
            rows = self.env.cr.fetchall()
            invoice_line_ids = [r[0] for r in rows]
        invoice_lines = self.env['account.move.line'].sudo().browse(invoice_line_ids)
        invoiced_items = []
        total_invoiced = 0.0
        for line in invoice_lines:
            amount = 0.0
            if line.analytic_distribution:
                dist_pct = line.analytic_distribution.get(str(analytic_id), 0.0)
                amount = line.price_subtotal * (float(dist_pct) / 100.0)
            else:
                amount = line.price_subtotal
            invoiced_items.append({
                'ref': line.move_id.name,
                'desc': line.name or '',
                'amount': amount,
            })
            total_invoiced += amount
        total_cost = total_staff_cost + indirect_cost + total_outsourced + total_direct
        profit = total_invoiced - total_cost
        profit_percent = (profit / total_invoiced * 100.0) if total_invoiced > 0 else 0.0
        # Task Code Mapping (ADV, ESG, EA)
        task_code = 'EA'
        for task in project.task_ids:
            name = (task.name or '').lower()
            if 'esg' in name or 'environment' in name:
                task_code = 'ESG'
                break
            elif 'audit' in name or 'adv' in name:
                task_code = 'ADV'
                break
        return {
            'doc_ids': docids,
            'doc_model': 'project.profitability.report.wizard',
            'data': data,
            'project': project,
            'task_code': task_code,
            'staff_list': staff_list,
            'total_staff_cost': total_staff_cost,
            'indirect_cost': indirect_cost,
            'outsourced_items': outsourced_items,
            'total_outsourced': total_outsourced,
            'direct_items': direct_items,
            'total_direct': total_direct,
            'invoiced_items': invoiced_items,
            'total_invoiced': total_invoiced,
            'total_cost': total_cost,
            'profit': profit,
            'profit_percent': profit_percent,
        }