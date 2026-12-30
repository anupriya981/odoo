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
from datetime import datetime
from collections import defaultdict


class ProjectCroweReportInherit(models.TransientModel):
    """
       Extend project report wizard to generate profitability data
       including costs, invoiced amounts, and task-level breakdown.
       """
    _inherit = 'project.crowe.report'

    def action_print_pdf(self):
        """
        Generate and return the profitability PDF report.
        - Fetches report data
        - Triggers QWeb PDF report action
        """
        self.ensure_one()
        data = self._get_report_data()
        return self.env.ref('crowe_timesheet.action_report_profitability_pdf').report_action(self, data=data)

    def _get_report_data(self):
        """
        Prepare profitability report data for selected filters.
        - Filters projects by date, customer, user, and project
        - Computes per-task:
          * hours, staff cost, indirect cost, outsourced and direct cost
          * invoiced amount using analytic distribution
          * profit and profit percentage
        - Aggregates totals at project level
        - Returns structured data for report rendering
        """
        domain = []
        if self.from_date:
            domain.append(('create_date', '>=', self.from_date))
        if self.to_date:
            domain.append(('create_date', '<=', self.to_date))
        if self.project_ids:
            domain.append(('id', 'in', self.project_ids.ids))
        if self.customer_id:
            domain.append(('partner_id', '=', self.customer_id.id))
        if self.user_id:
            domain.append(('user_id', '=', self.user_id.id))
        projects = self.env['project.project'].search(domain)
        project_list = []
        for rec in projects:
            cost_details = {
                'staff_cost': 0.0,
                'indirect': 0.0,
                'outsourced': 0.0,
                'direct': 0.0,
                'total_cost': 0.0,
                'total_hours': 0.0,
            }
            task_codes = set()
            tasks_data = []
            task_invoiced_map = defaultdict(float)
            total_invoiced = 0.0
            if rec.analytic_account_id:
                self.env.cr.execute("""
                    SELECT aml.price_subtotal, aml.analytic_distribution, aml.task_id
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
                    amount = row['price_subtotal'] * (pct / 100.0)
                    total_invoiced += amount
                    if row['task_id']:
                        task_invoiced_map[row['task_id']] += amount
            for task in rec.task_ids:
                task_name_lower = (task.name or '').lower()
                if 'audit' in task_name_lower or 'adv' in task_name_lower:
                    task_code = 'ADV'
                elif 'tax' in task_name_lower or 'esg' in task_name_lower:
                    task_code = 'ESG'
                else:
                    task_code = 'EA'
                task_codes.add(task_code)
                timesheets = task.timesheet_ids.sudo().filtered(
                    lambda l: not l.is_autofill_unchargeable
                )
                emp_data = defaultdict(lambda: {'hours': 0.0, 'cost': 0.0})
                staff_cost_task = 0.0
                task_hours = 0.0
                for ts in timesheets:
                    rate = ts.employee_id.hourly_cost if ts.employee_id else 0.0
                    line_cost = ts.unit_amount * rate
                    emp_name = ts.employee_id.name if ts.employee_id else 'Unknown'
                    emp_data[emp_name]['hours'] += ts.unit_amount
                    emp_data[emp_name]['cost'] += line_cost
                    staff_cost_task += line_cost
                    task_hours += ts.unit_amount
                employees_list = [
                    {'name': name, 'hours': vals['hours'], 'cost': vals['cost']}
                    for name, vals in sorted(emp_data.items())
                ]
                indirect_task = staff_cost_task * 0.25
                non_ts_analytic_lines = self.env['account.analytic.line'].sudo().search([
                    ('task_id', '=', task.id),
                    ('employee_id', '=', False)
                ])
                outsourced_task = sum(non_ts_analytic_lines.filtered(
                    lambda l: 'outsourced' in (l.product_id.name or '').lower() or
                              'outsourced' in (l.name or '').lower()
                ).mapped('amount')) * -1.0
                direct_task = sum(non_ts_analytic_lines.filtered(
                    lambda l: 'outsourced' not in (l.product_id.name or '').lower() and
                              'outsourced' not in (l.name or '').lower()
                ).mapped('amount')) * -1.0
                total_cost_task = staff_cost_task + indirect_task + outsourced_task + direct_task
                cost_details['staff_cost'] += staff_cost_task
                cost_details['indirect'] += indirect_task
                cost_details['outsourced'] += outsourced_task
                cost_details['direct'] += direct_task
                cost_details['total_cost'] += total_cost_task
                cost_details['total_hours'] += task_hours
                task_invoiced = task_invoiced_map[task.id]
                task_profit = task_invoiced - total_cost_task
                task_profit_percent = (task_profit / task_invoiced * 100.0) if task_invoiced > 0 else 0.0
                tasks_data.append({
                    'task_name': task.name or '',
                    'task_code': task_code,
                    'staff_in_charge': task.auditor_id.name if task.auditor_id else '',
                    'hours': task_hours,
                    'staff_cost': staff_cost_task,
                    'indirect': indirect_task,
                    'outsourced': outsourced_task,
                    'direct': direct_task,
                    'total_cost': total_cost_task,
                    'invoiced': task_invoiced,
                    'profit': task_profit,
                    'profit_percent': task_profit_percent,
                    'employees': employees_list,
                })
            profit = total_invoiced - cost_details['total_cost']
            profit_percent = profit / total_invoiced * 100 if total_invoiced > 0 else 0
            project_task_details = [{'task_code': tc} for tc in task_codes]
            project_list.append({
                'project_code': rec.name.split('/')[0] if '/' in rec.name else rec.name,
                'project_name': rec.name,
                'client_name': rec.partner_id.name or '',
                'manager': '',
                'task_details': project_task_details,
                'task_code': '/'.join(sorted(list(task_codes))) if task_codes else '',
                'total_hours': cost_details['total_hours'],
                'staff_cost': cost_details['staff_cost'],
                'indirect': cost_details['indirect'],
                'outsourced': cost_details['outsourced'],
                'direct': cost_details['direct'],
                'total_cost': cost_details['total_cost'],
                'invoiced': total_invoiced,
                'total_invoiced': total_invoiced,
                'profit': profit,
                'profit_percent': profit_percent,
                'tasks': tasks_data,
            })
        return {
            'data': project_list,
            'filters': {
                'team': self.user_id.name if self.user_id else 'All Teams',
                'period': '{} - {}'.format(
                    self.from_date.strftime('%d/%m/%Y') if self.from_date else '',
                    self.to_date.strftime('%d/%m/%Y') if self.to_date else ''
                ),
            }
        }


class ProjectProfitabilityPdfReport(models.AbstractModel):
    _name = 'report.crowe_timesheet.report_profitability_pdf_template'
    _description = 'Profitability PDF Report'

    @api.model
    def _get_report_values(self, docids, data=None):
        """Prepare report values for QWeb template.
        - Uses precomputed report data or generates it from wizard
        - Groups task data by staff in charge and task code
        - Computes subtotals and grand totals for report display"""
        if not data:
            wizard = self.env['project.crowe.report'].browse(docids)
            data = wizard._get_report_data()
        manager_stats = defaultdict(lambda: defaultdict(lambda: {
            'staff_cost': 0.0, 'indirect': 0.0, 'outsourced': 0.0, 'direct': 0.0,
            'total_cost': 0.0, 'invoiced': 0.0, 'profit': 0.0, 'total_hours': 0.0
        }))
        grand_total = {
            'staff_cost': 0.0, 'indirect': 0.0, 'outsourced': 0.0, 'direct': 0.0,
            'total_cost': 0.0, 'invoiced': 0.0, 'profit': 0.0, 'total_hours': 0.0
        }
        for pro in data['data']:
            for task in pro.get('tasks', []):
                m = task.get('staff_in_charge') or 'Unassigned'
                tc = task.get('task_code', '').split('/')[0] if task.get('task_code') else ''
                stats = manager_stats[m][tc]
                stats['staff_cost'] += task.get('staff_cost', 0.0)
                stats['indirect'] += task.get('indirect', 0.0)
                stats['outsourced'] += task.get('outsourced', 0.0)
                stats['direct'] += task.get('direct', 0.0)
                stats['total_cost'] += task.get('total_cost', 0.0)
                stats['invoiced'] += task.get('invoiced', 0.0)
                stats['profit'] += task.get('profit', 0.0)
                stats['total_hours'] += task.get('hours', 0.0)
            for key in grand_total.keys():
                grand_total[key] += pro.get(key, 0.0)
        return {
            'data': data['data'],
            'filters': data['filters'],
            'manager_stats': manager_stats,
            'grand_total': grand_total,
        }