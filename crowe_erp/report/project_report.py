from odoo import fields, models
import json
import base64
from odoo.tools import date_utils
import io

try:
    from odoo.tools.misc import xlsxwriter
except ImportError:
    import xlsxwriter


class ProjectReport(models.TransientModel):
    _name = 'project.crowe.report'

    from_date = fields.Date(string='From', required=True)
    to_date = fields.Date(string='To')
    customer_id = fields.Many2one('res.partner', string='Customer')
    user_id = fields.Many2one('res.users', string='Project Manager')
    project_ids = fields.Many2many('project.project', string='Projects')

    def action_print_report(self):
        query = """select id from project_project where create_date > %s"""
        value = [self.from_date]
        where = ""
        if self.to_date:
            where = " and create_date < %s"
            value.append(self.to_date)
        if self.customer_id:
            where += " and partner_id = %s"
            value.append(self.customer_id.id)
        if self.user_id:
            where += " and user_id = %s"
            value.append(self.user_id.id)
        if self.project_ids:
            where += " and id in %s"
            value.append(tuple(self.project_ids.ids))
        if where:
            query += where
        self._cr.execute(query,tuple(value))
        data = self._cr.dictfetchall()
        project_value = [item['id'] for item in data]
        print(project_value)
        project_ids = self.env['project.project'].browse(project_value)
        print(project_ids)
        project_list = []
        for rec in project_ids:
            cost_lines = []
            task_details = []
            for task in rec.task_ids:
                user_details = []
                for emp in task.timesheet_ids.mapped('employee_id.id'):
                    hours_spend = sum(task.timesheet_ids.sudo().search(
                        [('task_id', '=', task.id),
                         ('employee_id', '=', emp)]).mapped('unit_amount'))
                    user_details.append({
                        'employee_name': self.env['hr.employee'].sudo().browse(
                            emp).name,
                        'hours_spend': hours_spend,
                        'cost': self.env['hr.employee'].sudo().browse(
                            emp).hourly_cost * hours_spend
                    })
                    cost_lines.append(self.env['hr.employee'].sudo().browse(
                        emp).hourly_cost * hours_spend)
                task_details.append({
                    'task_name': task.name,
                    'user_details': user_details,
                    'Total_hours': sum(task.timesheet_ids.sudo().search(
                        [('task_id', '=', task.id)]).mapped('unit_amount')),
                    'proposal_amount': task.sale_line_id.price_subtotal,
                    'state': self.check_state(task.state),
                    'wo_com_date': self.env['work.order'].sudo().search(
                        [('task_id', '=', task.id)],
                        limit=1).date_of_commencement,
                    'date_deadline': task.date_deadline if task.date_deadline else None
                })
            project_list.append({
                'project_name': rec.name,
                'budgeted_hours': rec.estimated_hours,
                'Proposal_Amount': rec.sale_order_id.amount_total,
                'task_details': task_details,
                'total_invoiced': rec.total_invoiced,
                'amount_due': rec.total_invoiced - sum(
                    self.env['account.move'].sudo().search([('id', '=', rec.id), (
                        'payment_state', '=', 'paid')]).mapped(
                        'amount_total')),
                'total_hrs_spend': sum(
                    self.env['account.analytic.line'].sudo().search(
                        [('project_id', '=', rec.id)]).mapped('unit_amount')),
                'total_cost': sum(cost_lines)
            })
        data = {
            'data': project_list,
        }
        today = fields.Date.today()
        return {
            'type': 'ir.actions.report',
            'data': {'model': 'project.crowe.report',
                     'options': json.dumps(data,
                                           default=date_utils.json_default),
                     'output_format': 'xlsx',
                     'report_name': f'Project Analysis Report {today}'},
            'report_type': 'xlsxc',
        }

    def get_xlsx_report_crowe(self,data,response):
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output, {'in_memory': True})
        sheet = workbook.add_worksheet()

        company = self.env.user.company_id
        logo_data = company.logo
        logo_binary = base64.b64decode(logo_data)
        image = io.BytesIO(logo_binary)

        sheet.insert_image('K1', 'filename', {'image_data': image})
        head = workbook.add_format(
            {'align': 'center',
            'valign': 'vcenter', 'bold': True, 'font_size': 15,
             'bg_color': '#FFD580'})
        txt = workbook.add_format(
            {'font_size': 10, 'bold': True, 'bg_color': '#000080',
            'font_color': '#FFFFFF',})
        txt2 = workbook.add_format(
            {'font_size': 10, 'bold': True, 'bg_color': '#FFD580'})
        txt1 = workbook.add_format({'font_size': 10})
        sheet.merge_range('A1:L3', 'PROJECT ANALYTIC REPORT', head)
        sheet.write_row('A4', ['Project', 'Task', 'User', 'Total Hours',
                               'Budgeted Hours', 'HR Rate (Cost)',
                               'Proposal Amount (Task Wise)',
                               'Amount Invoiced', 'Amount Due',
                               'Task Status', 'Task Commencement',
                               'Task Deadline'], txt)
        row = 4
        for pro in data['data']:
            sheet.write(int(row), 0, pro['project_name'], txt2)
            sheet.write(int(row), 1, None, txt2)
            sheet.write(int(row), 2, None, txt2)
            sheet.write(int(row), 4, pro['budgeted_hours'], txt2)
            sheet.write(int(row), 3, pro['total_hrs_spend'], txt2)
            total_hr_rate = []
            sheet.write(int(row), 5, sum(total_hr_rate), txt2)
            sheet.write(int(row), 6, pro['Proposal_Amount'], txt2)
            sheet.write(int(row), 7, pro['total_invoiced'], txt2)
            sheet.write(int(row), 8, pro['amount_due'], txt2)
            sheet.write(int(row), 5, pro['total_cost'], txt2)
            sheet.write(int(row), 9, None, txt2)
            sheet.write(int(row), 10, None, txt2)
            sheet.write(int(row), 11, None, txt2)
            row += 1
            for rec in pro['task_details']:
                sheet.write(int(row), 1, rec['task_name'], txt1)
                sheet.write(int(row), 6, rec['proposal_amount'], txt1)
                sheet.write(int(row), 6, rec['proposal_amount'], txt1)
                sheet.write(int(row), 9, rec['state'], txt1)
                sheet.write(int(row), 10, rec['wo_com_date'], txt1)
                sheet.write(int(row), 11, rec['date_deadline'], txt1)
                row += 1
                for user in rec['user_details']:
                    sheet.write(int(row), 2, user['employee_name'], txt1)
                    sheet.write(int(row), 3, user['hours_spend'], txt1)
                    sheet.write(int(row), 5, user['cost'], txt1)
                    total_hr_rate.append(user['cost'])
                    row += 1
        sheet.set_column(1, 100, 18)
        workbook.close()
        output.seek(0)
        response.stream.write(output.read())
        output.close()

    def check_state(self, state):
        states = {
            'new': 'New',
            'allocated': 'Allocated',
            'wo_created':'Work Order Created',
            'wo_completed': 'Work Order Approved',
            'field_work_started': 'Field Work Started',
            'field_work_completed': 'Field Work Completed',
            'supervisor_sign_off': 'Supervisor Check',
            'reviewer_sign_off': 'Manager Review',
            'engagement_partner': 'Engagement Partner Review',
            'preliminary_clearance': 'Preliminary clearance',
            'draft_report_delivered': 'Draft Delivered',
            'final_clearance': 'Final Clearance',
            'audit_partner_sign_off': 'Engagement Partner Sign Off',
            'deliver_final_report': 'Final Delivered',
            'complete': 'Complete'

        }
        if states[state]:
            return states[state]