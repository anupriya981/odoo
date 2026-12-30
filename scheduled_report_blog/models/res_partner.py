# -*- coding: utf-8 -*-
from odoo import _,api, fields, models
import base64
from odoo.exceptions import UserError


class ResPartner(models.Model):
   _inherit = 'res.partner'


   education_role = fields.Selection(
       [
           ('teacher','Teacher'),
           ('student','Student'),
       ]
   )
   order_count = fields.Integer(compute="_compute_order_count", store=True,
)

   @api.depends('sale_order_ids.state')
   def _compute_order_count(self):

       for partner in self:
           partner.order_count = len(
               partner.sale_order_ids.filtered(
                   lambda so: so.state == 'sale'
               )
           )
           data = self.env['res.partner'].browse(10).read(['name', 'email'])
           print('dataaaaaaa', data)
           datato = self.env['res.partner'].search_read(
               domain=[('is_company', '=', True)],
               fields=['name', 'email']
           )
           print(datato)
           countww = self.env['res.partner'].search_count([
               ('is_company', '=', True)
           ])
           print(countww)
           results = self.env['res.partner'].name_search('John')
           print(results)
           recordspppp = self.env['res.partner'].search_fetch(
               domain=[('is_company', '=', True)],
               field_names=['name', 'email']
           )
           print(recordspppp)
           datalll = self.env['sale.order'].read_group(
               domain=[],
               fields=['amount_total'],
               groupby=['state']
           )
           print(datalll)
           sorted_orders = recordspppp.sorted(
               key=lambda o: o.create_date,
               reverse=True
           )
           print(sorted_orders)



           print(partner.order_count)


   outstanding_amount = fields.Float(compute="_compute_outstanding_amount")

   @api.depends('invoice_ids.amount_residual')
   def _compute_outstanding_amount(self):
       for partner in self:
           partner.outstanding_amount = sum(
               partner.invoice_ids.mapped('amount_residual')
           )

           print('oustanding amount',partner.outstanding_amount)

   # @api.model
   # def send_weekly_student_performance_report(self):
   #     # Get all teachers with email
   #     teachers = self.search([
   #         ('education_role', '=', 'teacher'),
   #         ('email', '!=', False)
   #     ])
   #
   #     if not teachers:
   #         return
   #
   #     # Get email template
   #     template = self.env.ref(
   #         'scheduled_report_blog.email_template_teacher_performance_report',
   #         raise_if_not_found=False
   #     )
   #     if not template:
   #         return
   #
   #     # Get report action
   #     report_action = self.env.ref(
   #         'scheduled_report_blog.action_student_performance_report',
   #         raise_if_not_found=False
   #     )
   #     if not report_action:
   #         return
   #
   #     # Get all student.performance records
   #     performance_records = self.env['student.performance'].search([])
   #
   #     # Generate PDF once
   #     pdf_content, _ = report_action._render_qweb_pdf(report_action.id, performance_records.ids)
   #     pdf_base64 = base64.b64encode(pdf_content)
   #
   #     # Create attachment
   #     attachment = self.env['ir.attachment'].create({
   #         'name': 'Student_Performance_Report.pdf',
   #         'type': 'binary',
   #         'datas': pdf_base64,
   #         'res_model': 'res.partner',
   #     })
   #
   #     # Send email to each teacher
   #     for teacher in teachers:
   #         template.send_mail(
   #             teacher.id,
   #             email_values={'attachment_ids': [(4, attachment.id)]},
   #             force_send=True
   #         )

   @api.model
   def send_student_homework_reminder(self):
       print('asd')
       template = self.env.ref(
           'scheduled_report_blog.email_template_student_homework',
           raise_if_not_found=False
       )
       if not template:
           return

       students = self.search([
           ('education_role', '=', 'student'),
           ('email', '!=', False)
       ])

       for student in students:
           template.send_mail(student.id, force_send=True)
