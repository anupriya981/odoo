# -*- coding: utf-8 -*-

from odoo import models, fields, api
from datetime import datetime, timedelta
from markupsafe import Markup


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    install_status_change_date = fields.Datetime(string='Install Status Change Date')
    second_logistics_touch_sent = fields.Boolean(string='Second Logistics Touch Sent', default=False)
    add_site_photos = fields.Boolean(string='Add Site Photos Mail', default=False)
    ready_for_install = fields.Boolean(string='Ready For Install Mail', default=False)
    sas_date_field = fields.Datetime(string='Install Status Change Date')
    current_date = fields.Datetime(string='current date')
    sas_mail_send = fields.Boolean(string='SAS Mail Send')
    mail_after_months_bool = fields.Boolean(string='Mail After Months')
    installation_scheduled_date = fields.Boolean(string='Install Scheduled Date')
    trying_to_reach_mail = fields.Boolean(string='Trying to reach mail')
    trying_to_reach_start_date = fields.Datetime(string='Trying to reach initial date')
    end_date = fields.Datetime(string='Trying to reach initial date')
    unit_in_pro_mail = fields.Boolean(string='Unit In Production')
    unit_in_pro_date = fields.Datetime(string='Unit in Production flwup date')
    hold_per_customer_mail = fields.Boolean(string='Hold Per Customer Mail')
    hold_per_customer_date = fields.Datetime(string='Hold Per Customer Date')
    customer_awating_mail = fields.Boolean(string='Customer Awaiting Call mail')
    mmb_review_mail = fields.Boolean(string='MMB Review Mail')
    comm_15_mail = fields.Boolean(string='MMB Review Mail')
    comm_45_date = fields.Datetime(string='MMB Review Date')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('install_status') == 'Customer Awaiting Initial Call':
                future_date = fields.Datetime.to_string(datetime.now() + timedelta(days=5))
                vals['install_status_change_date'] = future_date
        return super().create(vals_list)

    def write(self, vals):
        if 'install_status' in vals:
            if vals['install_status'] == 'Customer Awaiting Initial Call':
                future_date = fields.Datetime.to_string(datetime.now() + timedelta(days=5))
                vals['install_status_change_date'] = future_date
                
            if vals['install_status'] in ['Ready for Install', 'Scheduled install date']:
                for order in self:
                    est_date = vals.get('est_installation_date', order.est_installation_date)
                    if not est_date:
                        from odoo.exceptions import UserError
                        raise UserError(f"This status requires the following fields: Estimated Installation Date")
        return super().write(vals)

    @api.model
    def second_logistics_touch(self):
        """scheduled action for Second Logistics Touch-5 Day no status change"""
        orders = self.env['sale.order'].search(
            [('company_id', '=', 'Survive-A-Storm'), ('product_family', '=', 'SAS - RESI'),
             ('install_status', '=', 'Customer Awaiting Initial Call'), ])

        for order in orders:
            if order.install_status_change_date:
                if order.install_status_change_date == datetime.now() and order.second_logistics_touch_sent == False:
                    partner = order.partner_id
                    if partner.email:
                        # Send Email
                        mail_values = {
                            'subject': 'Survive-A-Storm Shelters Order Update',
                            # 'email_from': 'noreply@yourcompany.com',
                            'email_to': partner.email,
                            'body_html': (
                                f'<p>Hello {partner.name},'
                                f'<p>I apologize for the delayed response.I am currently working with the other orders and am making my way to processing yours as quickly as possible.i will be in touch with you soon.'
                                'please contact Jessica Kelly at 405-643-8110 by call/text or at jessicak@redguard.com by email if urgent response is needed. </p>'

                                f'<p>Best regards,</p>'
                                f'{order.company_id.name}'
                            ), }
                        self.env['mail.mail'].create(mail_values).send()
                        order.second_logistics_touch_sent = True

        # SAS Review
        sas_review_orders = self.env['sale.order'].search(
            [('company_id', '=', 'Survive-A-Storm'), ('product_family', '=', 'SAS - RESI'),
             ('install_status', 'in', ['Installed', 'Delivered', 'Shipped to customer'])])
        for sas_order in sas_review_orders:
            if sas_order.sas_date_field and not sas_order.mail_after_months_bool:
                sas_order.current_date = datetime.now().date()
                if sas_order.sas_date_field == sas_order.current_date:
                    if sas_order.partner_id.email:
                        link_url = 'https://www.google.com/maps/place/Survive-A-Storm+Shelters/@30.8222132,-83.9971583,990m/data=!3m2!1e3!4b1!4m6!3m5!1s0x88edb51e14b4fb7b:0x858669f567fa5d1!8m2!3d30.8222132!4d-83.9971583!16s%2Fg%2F11qyw63qwv?entry=ttu&g_ep=EgoyMDI1MDkxNC4wIKXMDSoASAFQAw%3D%3D'
                        mail_values = {
                            'subject': 'We’d love your feedback!',
                            'email_to': sas_order.partner_id.email,
                            'body_html': (
                                f'<p>Dear {sas_order.partner_id.name}</p>'

                                f'<p>At Survive-A-Storm Shelters, we deeply value your feedback.Our team is dedicated to providing an exceptional shopping experience from start to finish.and your insights are crucial in helping us improve.</p>'

                                f'<p>We would grateful if you could leave a review by clicking the link below.Your feedback will help us streamline our processes and ensure every customer receives the best possible service.</p>'

                                f'<p>Please follow this link to the'f' <a href="{link_url}" target="_blank">Survive-A-Storm Shelters Google Page</a></p>'

                                f'<p>Upon completion of your review, you will receive a $10.00 Amazon gift card.If you include photos of your shelter installed.you will receive a $20.00 Amazon gift card.How would you like to receive this? Email or snail mail?'
                                f'And don`t forget-if a friend or family member purchases a shelter and mentions your name as their referral,we will send you a $100 Visa gift card as our way of saying thank you.</p>'

                                f'<p>We truly appreciate your support in helping us save lives, one shelter at a time.</p>'

                                f'<p>Best Regards,</p>'
                                f'{sas_order.user_id.name} and Your Friends at Survive-A-Storm Shelters.'
                            ),
                        }
                        self.env['mail.mail'].create(mail_values).send()
                        sas_order.mail_after_months_bool = True

        # trying to reach customer
        trying_to_reach_orders = self.env['sale.order'].search(
            [('company_id', '=', 'Survive-A-Storm'), ('product_family', '=', 'SAS - RESI'),
             ('install_status', '=', 'Trying to reach customer')])

        for record in trying_to_reach_orders:
            if record.trying_to_reach_start_date:
                diff = fields.Datetime.now() - record.trying_to_reach_start_date
                total_days = diff.days if hasattr(diff, "days") else int(diff)

                # check multiples of 3 days (business days handling can be added separately)
                if total_days in [3, 6, 9, 12, 15]:
                    if record.partner_id.email:
                        mail_values = {
                            'subject': 'We Are Trying to Reach You About Your Storm Shelter',
                            'email_to': record.partner_id.email,
                            'body_html': (
                                f'Hello {record.partner_id.name}'

                                f'<p>We have been trying to reach you regarding your storm shelter delivery and/or installation. Please call us to discuss your preferred delivery date and time.</p>'

                                f'<p>Jessica kelly can be reached at (405)643-8110 or jessicak@redguard.com for scheduling.</p>'

                                f'Best regards,'
                                f'<p>{record.company_id.name}</p>'
                            ),
                        }
                        self.env['mail.mail'].create(mail_values).send()

        # unit in production
        unit_in_pro = self.env['sale.order'].search(
            [('company_id', '=', 'Survive-A-Storm'), ('product_family', '=', 'SAS - RESI'),
             ('install_status', '=', 'Unit in production')])
        for record in unit_in_pro:
            record.current_date = datetime.now().date()
            product_lines = record.order_line.mapped('product_id.name')
            product_list = ", ".join(product_lines)
            if record.unit_in_pro_date == record.current_date:
                if record.partner_id.email:
                    mail_values = {
                        'subject': 'Your Survive-A-Storm Shelter is in Production',
                        'email_to': record.partner_id.email,
                        'body_html': (
                            f'Hello {record.partner_id.name}'
                            f'<p>Thank you for choosing Survive-A-Storm as we look forward to protecting you and your family. Your {product_list} is currently in production, we will be contacting you when your unit is ready to be scheduled for delivery and/or installation.</p>'

                            f'Best regards,'
                            f'<p>{record.company_id.name}</p>'
                        ),
                    }
                    self.env['mail.mail'].create(mail_values).send()

                if record.partner_id.mobile:
                    message_body = (
                        f'This is Survive-A-Storm shelters, reaching out to let you know that we have received your'
                        f' order and your {product_list} is currently in production. Once we have a shelter available we'
                        f' will be reaching back out to schedule an installation or delivery date with you. Thank you!'
                    )
                    sms_record = self.env['sms.sms'].create({
                        'number': order.partner_id.mobile,
                        'body': message_body,
                    })
                    sms_record._send_twilio_sms()

        # hold for customer
        hold_for_customer = self.env['sale.order'].search(
            [('company_id', '=', 'Survive-A-Storm'), ('product_family', '=', 'SAS - RESI'),
             ('install_status', '=', 'Hold Per Customer Request')])
        for record in hold_for_customer:
            if record.hold_per_customer_date:
                diff = fields.Datetime.now() - record.hold_per_customer_date
                total_days = diff.days if hasattr(diff, "days") else int(diff)

                # check multiples of 3 days (business days handling can be added separately)
                if total_days in [30, 60, 90, 120, 150]:
                    if record.partner_id.email:
                        mail_values = {
                            'subject': 'Your Storm Shelter Delivery Reminder',
                            'email_to': order.partner_id.email,
                            'body_html': (
                                f'Hello {order.partner_id.name}'

                                f'<p>Please call us when you are ready for your shelter delivery. we kindly ask that you contact us at least 1 week ahead of your preferred delivery date to allow the Logistics Team time to process you order.</p>'

                                f'Best regards,'
                                f'<p>{order.company_id.name}</p>'
                            ),
                        }
                        self.env['mail.mail'].create(mail_values).send()
                        order.hold_per_customer_mail = True
        comm_45_days = self.env['sale.order'].search(
            [('company_id', '=', 'Survive-A-Storm'), ('product_family', '=', 'SAS - COMM'), ('state', '=', 'sent')])
        for record in comm_45_days:
            if record.comm_45_date:
                record.current_date = datetime.now().date()
                if record.comm_45_date == record.current_date:
                    if record.partner_id.email:
                        mail_values = {
                            'subject': 'Your Survive-A-Storm Quote has Expired',
                            'email_to': order.partner_id.email,
                            'body_html': (
                                f'<p>Your Commercial Shelter quote has expired.</p>'
                                f'<p>Please contact us to obtain an update quote.</p>'
                            ),
                        }
                        self.env['mail.mail'].create(mail_values).send()

    def rgds_automation_send_mail(self):
        """rgds automations 2"""

        # site photos upload
        for order in self:
            if order.company_id.name == 'Survive-A-Storm' and \
                    order.product_family == 'SAS - RESI' and \
                    order.pre_install_photos and \
                    not order.add_site_photos:
                mail_values = {
                    'subject': 'Site Photos Have Been Added  ',
                    'email_to': 'jessicak@redguard.com',
                    'body_html': (
                        f'<p>Attachments Have Been Added for Sales Order: {order.name}</p>'
                        f'<p>Customer: {order.partner_id.name}</p>'
                    ),
                }
                self.env['mail.mail'].create(mail_values).send()
                order.message_post(body=mail_values.get('body_html'), subject=mail_values.get('subject'))
                order.add_site_photos = True

            # Ready for install
            if order.state == 'sale' and order.install_status != 'Ready for Install':
                order.ready_for_install = False

            if order.state == 'sale':
                if order.company_id.name == 'Survive-A-Storm' and \
                        order.product_family == 'SAS - RESI' and \
                        order.install_status == 'Ready for Install' and \
                        not order.ready_for_install:

                    product_lines = order.order_line.mapped('product_id.name')
                    product_list = ", ".join(product_lines)

                    if order.partner_id.email:
                        mail_values = {
                            'subject': 'Ready to Schedule Installation    ',
                            'email_to': order.partner_id.email,
                            'body_html': (
                                f'<p>Hello {order.partner_id.name}</p>'

                                f'<p>I am reaching out to inform you that the {product_list} that you ordered is now ready to be schedulled for installation. The expected installation date is {order.est_installation_date}. Please note this is will not be scheduled without confirmation, either via phone, text or email. Please contact Jessica Kelly at 405-643-8110 to confirm scheduling by call/text or at jessicak@redguard.com by email.</p>'

                                f'<p>Best regards, </p>'
                                f'{order.company_id.name}'
                            ),
                        }
                        self.env['mail.mail'].create(mail_values).send()
                        order.message_post(body=Markup(mail_values.get('body_html')),
                                           subject=mail_values.get('subject'))
                        order.ready_for_install = True
                    if order.partner_id.mobile:
                        message_body = (
                            f'Hello, this is Jessica Kelly, Survive-A-Storm Shelters installation coordinator.'
                            f'Your storm shelter is ready for installation. Estimated installation date is {order.est_installation_date}. '
                            f'Please confirm via text, call or email at jessicak@redguard.com.'
                            f'No dates will be scheduled without confirmation. Thank you! I look forward to hearing from you.'
                        )
                        sms_record = self.env['sms.sms'].create({
                            'number': order.partner_id.mobile,
                            'body': message_body,
                        })
                        sms_record._send_twilio_sms()

            # SAS Review
            if order.state == 'sale' and order.install_status not in ['Installed', 'Delivered', 'Shipped to customer']:
                order.sas_mail_send = False

            if order.state == 'sale':
                if order.company_id.name == 'Survive-A-Storm' and \
                        order.product_family == 'SAS - RESI' and \
                        order.install_status in ['Installed', 'Delivered', 'Shipped to customer'] and \
                        not order.sas_mail_send:

                    if order.partner_id.email:
                        link_url = 'https://www.google.com/maps/place/Survive-A-Storm+Shelters/@30.8222132,-83.9971583,990m/data=!3m2!1e3!4b1!4m6!3m5!1s0x88edb51e14b4fb7b:0x858669f567fa5d1!8m2!3d30.8222132!4d-83.9971583!16s%2Fg%2F11qyw63qwv?entry=ttu&g_ep=EgoyMDI1MDkxNC4wIKXMDSoASAFQAw%3D%3D'
                        mail_values = {
                            'subject': 'We’d love your feedback!',
                            'email_to': order.partner_id.email,
                            'body_html': (
                                f'<p>Dear {order.partner_id.name}</p>'

                                f'<p>At Survive-A-Storm Shelters, we deeply value your feedback. Our team is dedicated to providing an exceptional shopping experience from start to finish.and your insights are crucial in helping us improve.</p>'

                                f'<p>We would grateful if you could leave a review by clicking the link below.Your feedback will help us streamline our processes and ensure every customer receives the best possible service.</p>'

                                f'<p>Please follow this link to the'f' <a href="{link_url}" target="_blank">Survive-A-Storm Shelters Google Page</a></p>'

                                f'<p>Upon completion of your review, you will receive a $10.00 Amazon gift card. If you include photos of your shelter installed. you will receive a $20.00 Amazon gift card.How would you like to receive this? Email or snail mail?'
                                f'And don`t forget-if a friend or family member purchases a shelter and mentions your name as their referral, we will send you a $100 Visa gift card as our way of saying thank you.</p>'

                                f'<p>We truly appreciate your support in helping us save lives, one shelter at a time.</p>'

                                f'<p>Best Regards,</p>'
                                f'{order.user_id.name} and Your Friends at Survive-A-Storm Shelters.'
                            ),
                        }
                        self.env['mail.mail'].create(mail_values).send()
                        order.message_post(body=Markup(mail_values.get('body_html')),
                                           subject=mail_values.get('subject'))
                        order.sas_mail_send = True
                        order.sas_date_field = (datetime.now().date() + timedelta(days=90))

            if order.state == 'sale' and order.install_status != 'Scheduled install date':
                order.installation_scheduled_date = False

            if order.state == 'sale':
                # Installation Schedule Date - Residential
                if order.company_id.name == 'Survive-A-Storm' and \
                        order.product_family == 'SAS - RESI' and \
                        order.install_status == 'Scheduled install date' and \
                        not order.installation_scheduled_date:
                    if order.partner_id.email:
                        mail_values = {
                            'subject': 'Your Storm Shelter Scheduled Installation Date',
                            'email_to': order.partner_id.email,
                            'body_html': (
                                f'<p>Hello {order.partner_id.name}</p>'

                                f'<p>Thank you for taking my call, Your installation date is scheduled for {order.est_installation_date}, Your installation time is estimated and will have a 4 hour window. The installation team will reach out to you via a phone call before installation to discuss their estimated time of arrival and when they are preparing to arrive at your location. Please reach out via phone at 405-643-8110 or email jessicak@redguard.com if you will need to reschedule, please give at least a 24 hour window.</p>'
                                f'<p>Best Regards, </p>'
                            ),
                        }
                        self.env['mail.mail'].create(mail_values).send()
                        order.message_post(body=Markup(mail_values.get('body_html')),
                                           subject=mail_values.get('subject'))
                        order.installation_scheduled_date = True

                    if order.partner_id.mobile:
                        message_body = (
                            f'Hello, Your storm shelter installation is scheduled for {order.est_installation_date}.If will you'
                            f' need to reschedule, please give a 24hr notice at 405-643-8110 or'
                            f' jessicak@redguard.com.'
                            f' Thank you! Jessica Kelly'
                        )
                        sms_record = self.env['sms.sms'].create({
                            'number': order.partner_id.mobile,
                            'body': message_body,
                        })
                        sms_record._send_twilio_sms()

            # Trying to reach customer - Residential

            if order.state == 'sale' and order.install_status != 'Trying to reach customer':
                order.trying_to_reach_mail = False

            if order.state == 'sale':

                if order.company_id.name == 'Survive-A-Storm' and \
                        order.product_family == 'SAS - RESI' and \
                        order.install_status == 'Trying to reach customer' and \
                        not order.trying_to_reach_mail:
                    if order.partner_id.email:
                        mail_values = {
                            'subject': 'We Are Trying to Reach You About Your Storm Shelter',
                            'email_to': order.partner_id.email,
                            'body_html': (
                                f'Hello {order.partner_id.name}'

                                f'<p>We have been trying to reach you regarding your storm shelter delivery and/or installation. Please call us to discuss your preferred delivery date and time.</p>'

                                f'<p>Jessica kelly can be reached at (405)643-8110 or jessicak@redguard.com for scheduling.</p>'

                                f'Best regards,'
                                f'<p>{order.company_id.name}</p>'
                            ),
                        }
                        self.env['mail.mail'].create(mail_values).send()
                        order.message_post(body=Markup(mail_values.get('body_html')),
                                           subject=mail_values.get('subject'))
                        order.trying_to_reach_mail = True
                        order.trying_to_reach_start_date = datetime.now().date()

                    if order.partner_id.mobile:
                        message_body = (
                            f'Hello, this is Jessica Kelly, with Survive-A-Storm. I have been trying to reach you,'
                            f' regarding your storm shelter installation/shipment. Please give me a call or text at'
                            f' 405-643-8110, or email at jessicak@redguard.com. Thank you, and I look forward to'
                            f' hearing from you! '
                        )
                        sms_record = self.env['sms.sms'].create({
                            'number': order.partner_id.mobile,
                            'body': message_body,
                        })
                        sms_record._send_twilio_sms()

            # unit in production
            if order.state == 'sale' and order.install_status != 'Unit in production':
                order.unit_in_pro_mail = False
                order.unit_in_pro_date = False

            if order.state == 'sale':
                if order.company_id.name == 'Survive-A-Storm' and \
                        order.product_family == 'SAS - RESI' and \
                        order.install_status == 'Unit in production' and \
                        not order.unit_in_pro_mail:
                    product_lines = order.order_line.mapped('product_id.name')
                    product_list = ", ".join(product_lines)
                    if order.partner_id.email:
                        mail_values = {
                            'subject': 'Your Survive-A-Storm Shelter is in Production',
                            'email_to': order.partner_id.email,
                            'body_html': (
                                f'Hello {order.partner_id.name}'
                                f'<p>Thank you for choosing Survive-A-Storm as we look forward to protecting you and your family. Your {product_list} is currently in production, we will be contacting you when your unit is ready to be scheduled for delivery and/or installation.</p>'

                                f'Best regards,'
                                f'<p>{order.company_id.name}</p>'
                            ),
                        }
                        self.env['mail.mail'].create(mail_values).send()
                        order.message_post(body=Markup(mail_values.get('body_html')),
                                           subject=mail_values.get('subject'))
                        order.unit_in_pro_mail = True
                        order.unit_in_pro_date = (datetime.now().date() + timedelta(days=14))
                    if order.partner_id.mobile:
                        message_body = (
                            f'This is Survive-A-Storm shelters, reaching out to let you know that we have received your'
                            f' order and your {product_list} is currently in production. Once we have a shelter available we'
                            f' will be reaching back out to schedule an installation or delivery date with you. Thank you!'
                        )
                        sms_record = self.env['sms.sms'].create({
                            'number': order.partner_id.mobile,
                            'body': message_body,
                        })
                        sms_record._send_twilio_sms()

            # Hold per customer
            if order.state == 'sale' and order.install_status != 'Hold Per Customer Request':
                order.hold_per_customer_mail = False
                order.hold_per_customer_date = False

            if order.state == 'sale':
                if order.company_id.name == 'Survive-A-Storm' and \
                        order.product_family == 'SAS - RESI' and \
                        order.install_status == 'Hold Per Customer Request' and \
                        not order.hold_per_customer_mail:

                    if order.partner_id.email:
                        mail_values = {
                            'subject': 'Your Storm Shelter Delivery Reminder',
                            'email_to': order.partner_id.email,
                            'body_html': (
                                f'Hello {order.partner_id.name}'

                                f'<p>Please call us when you are ready for your shelter delivery. we kindly ask that you contact us at least 1 week ahead of your preferred delivery date to allow the Logistics Team time to process you order.</p>'

                                f'Best regards,'
                                f'<p>{order.company_id.name}</p>'
                            ),
                        }
                        self.env['mail.mail'].create(mail_values).send()
                        order.message_post(body=Markup(mail_values.get('body_html')),
                                           subject=mail_values.get('subject'))
                        order.hold_per_customer_mail = True
                        order.hold_per_customer_date = datetime.now().date()

            # customer awaiting call
            if order.state == 'sale' and order.install_status != 'Customer Awaiting Initial Call':
                order.customer_awating_mail = False

            if order.state == 'sale':
                if order.company_id.name == 'Survive-A-Storm' and \
                        order.product_family == 'SAS - RESI' and \
                        order.install_status == 'Customer Awaiting Initial Call' and \
                        not order.customer_awating_mail:

                    if order.partner_id.email:
                        mail_values = {
                            'subject': 'Your Storm Shelter Order is Processing!',
                            'email_to': order.partner_id.email,
                            'body_html': (
                                f'<p>Hello {order.partner_id.name}</p>'

                                f'Your order has been received and entered into the processing phase. Please allow 10-15 days for processing.'
                                f'<p>We will reach out to begin the scheduling process for your delivery and/or installation based on your purchase.</p>'

                                f'Best regards,'
                                f'<p>{order.company_id.name}</p>'
                            ),
                        }
                        self.env['mail.mail'].create(mail_values).send()
                        order.message_post(body=Markup(mail_values.get('body_html')),
                                           subject=mail_values.get('subject'))
                        order.customer_awating_mail = True

            # MMB review
            if order.state == 'sale' and order.install_status != 'Matador – Pole Barns':
                order.mmb_review_mail = False

            if order.state == 'sale':
                if order.company_id.name == 'Matador Structures' and \
                        order.product_family == 'Matador – Pole Barns' and \
                        not order.mmb_review_mail:

                    if order.partner_id.email:
                        link_url = 'https://www.google.com/maps/place/Matador+Structures/@30.8219751,-83.9963814,900m/data=!3m2!1e3!4b1!4m6!3m5!1s0x88edb533d6f19d5d:0x65d6f84e61b42389!8m2!3d30.8219751!4d-83.9963814!16s%2Fg%2F11gm8qs23z?hl=en%02US&entry=ttu&g_ep=EgoyMDI1MDkxNi4wIKXMDSoASAFQAw%3D%3D'
                        mail_values = {
                            'subject': 'Your Storm Shelter Order is Processing!',
                            'email_to': order.partner_id.email,
                            'body_html': (
                                f'Dear {order.partner_id.name}'

                                f'<p>At Matador Structures, We deeply value your feedback. Our team is dedicated to providing an exceptional shopping experience from start to finish, and your insights are crucial in helping us improve.</p>'

                                f'<p>We would be grateful if you could leave a review by clicking the link below. Your feedback will help us streamline our processes and ensure every customer receives the best possible service.</p>'
                                f'Please follow this link to the <a href="{link_url}" target="_blank">Matador Structures Review Page</a>.'

                                f'<p>Upon completion of your review, you will receive a $10.00 Amazon gift card. if you include photos of your shelter installed. you will receive a $20.00 Amazon gift card. How would you like to receive this? E-mail or snail mail?'
                                f'<p>And don`t forget - if a friend or family member purchase a bam and mentions your name as referral, we will send you a $100 Visa gift card as our way of saying thank you.</p>'

                                f'<p>Thanks again for trusting Matador with your project.</p>'

                                f'Best Regards'
                                f'<p>{order.user_id.name} and Your Friends at Matador Structures.</p>'
                            ),
                        }
                        self.env['mail.mail'].create(mail_values).send()
                        order.message_post(body=Markup(mail_values.get('body_html')),
                                           subject=mail_values.get('subject'))
                        order.mmb_review_mail = True

                # Comm 15 days
            if order.state == 'sent' and order.product_family != 'SAS - COMM':
                order.comm_15_mail = False
                order.comm_45_date = False

            if order.state == 'sent':
                if order.company_id.name == 'Survive-A-Storm' and \
                        order.product_family == 'SAS - COMM' and \
                        not order.comm_15_mail:

                    if order.partner_id.email:
                        mail_values = {
                            'subject': 'Your Survive-A-Storm Quote is Set to Expire.',
                            'email_to': order.partner_id.email,
                            'body_html': (
                                f'{order.partner_id.name}, your quote is set to expire in 15 days.'

                                f'<p>If you plan to purchase within the next 15 days, please disregard this email.</p>'

                                f'<p>If your project is delayed, please reach out to ensure you have the most accurate quote.</p>'
                            ),
                        }
                        self.env['mail.mail'].create(mail_values).send()
                        order.message_post(body=Markup(mail_values.get('body_html')),
                                           subject=mail_values.get('subject'))
                        order.comm_15_mail = True
                        order.comm_45_date = datetime.now().date()
