# -*- coding: utf-8 -*-

from odoo import models, fields, api
from markupsafe import Markup


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    old_dominion_mail_sent = fields.Boolean(string="Old Dominion Mail Sent", default=False)
    customer_hotshot = fields.Boolean(string="Hotshot mail sent", default=False)
    customer_saia_mail = fields.Boolean(string="saia mail sent", default=False)
    use_old_dominion_template = fields.Boolean(string='Use Old Dominion SMS Template', compute='_compute_override_templates')
    use_saia_template = fields.Boolean(string='Use SAIA Template', compute='_compute_override_templates')
    ready_to_delivery_template = fields.Boolean(string='ready To Delivery Template', compute='_compute_override_templates')
    ready_delivery_mail = fields.Boolean(string='Ready For delivery mail')
    body = fields.Char()

    def _compute_override_templates(self):
        for picking in self:
            sales_order = picking.sale_id
            picking.use_old_dominion_template = (
                    picking.company_id.name == 'Survive-A-Storm' and
                    picking.sale_id.product_family == 'SAS - RESI' and
                    picking.carrier_id.name == 'Old Dominion' and
                    picking.carrier_tracking_ref and
                    picking.sale_id.install_status == 'Shipped to Customer - Old Dominion'
            )
            if picking.use_old_dominion_template:
                template = self.env.ref('rgds_automations.sms_template_old_dominion_delivery',
                                        raise_if_not_found=False)
                if template:
                    rendered = template._render_template(template.body, 'stock.picking', [picking.id])
                    content = rendered.get(picking.id, '').strip()
                    self.body = content

            # saia condition check
            picking.use_saia_template = (picking.company_id.name == 'Survive-A-Storm' and \
                    sales_order.product_family == 'SAS - RESI' and \
                    sales_order.install_status == 'Shipped to customer' and \
                    picking.carrier_id.name == 'Saia' and \
                    picking.scheduled_date != False and \
                    picking.carrier_tracking_ref
            )
            if picking.use_saia_template:
                template = self.env.ref('rgds_automations.sms_template_saia', raise_if_not_found=False)
                if template:
                    rendered = template._render_template(template.body, 'stock.picking', [picking.id])
                    content = rendered.get(picking.id, '').strip()
                    self.body = content

            # ready for delivery
            picking.ready_to_delivery_template = (picking.company_id.name == 'Survive-A-Storm' and \
                    sales_order.product_family == 'SAS - RESI' and \
                    sales_order.install_status == 'Ready for delivery' and \
                    picking.scheduled_date != False)

            if picking.ready_to_delivery_template:
                template = self.env.ref('rgds_automations.ready_to_delivery_template', raise_if_not_found=False)
                if template:
                    rendered = template._render_template(template.body, 'stock.picking', [picking.id])
                    content = rendered.get(picking.id, '').strip()
                    self.body = content


    @api.model
    def send_shipping_notification(self):

        for picking in self:
            sales_order = picking.sale_id
            partner = picking.partner_id

            # Check the full set of conditions

            if not sales_order or picking.old_dominion_mail_sent or not picking.move_line_ids:
                return

            if picking.company_id.name == 'Survive-A-Storm' and \
               sales_order.product_family == 'SAS - RESI' and \
               picking.carrier_id.name == 'Old Dominion' and \
               picking.carrier_tracking_ref and \
               sales_order.install_status == 'Shipped to Customer - Old Dominion':


                if partner.email:
                    template = self.env.ref('rgds_automations.automations_mail_template', raise_if_not_found=False)
                    if template:
                        template.send_mail(picking.id, force_send=True)
                        picking.old_dominion_mail_sent = True
                    # mail_values = {
                    #     'subject': 'Tracking number for your tornado shelter purchase',
                    #     'email_to': partner.email,
                    #
                    #     'body_html': (
                    #         f'<p>Dear {partner.name},</p>'
                    #
                    #         f'<p>Thank you for your purchase of a tornado shelter. your shelter has been assigned a tracking number through Old Dominion Freight Line. '
                    #         f'Please allow 24 to 48 hours for the tracking to update. please feel free to reach out to us at (405) 643-8110 or by replying to this email, if you have any questions.</p>'
                    #
                    #         f'<p>Expected ship date : {picking.scheduled_date.strftime("%Y-%m-%d")}</p>'
                    #         f'<p>PRO Number: {picking.carrier_tracking_ref}</p>'
                    #
                    #         f'<p>Please go to www.Odfl.com and insert tracking information for updates.</p>'
                    #
                    #         f'<p>Regards</p>'
                    #
                    #     ),
                    # }
                    # self.env['mail.mail'].create(mail_values).send()
                    # picking.old_dominion_mail_sent = True

            if not sales_order or picking.customer_hotshot or not picking.move_line_ids:
                return

            # ship to customer hotshot
            if picking.company_id.name == 'Survive-A-Storm' and \
                    sales_order.product_family == 'SAS - RESI' and \
                    sales_order.install_status == 'Shipped to Customer - Hotshot' and \
                    picking.scheduled_date != False:

                if partner.email:
                    product_names = ", ".join(
                        picking.move_line_ids.mapped("product_id.name")
                    )
                    ignored_products = ['Field Installation Weld Inspection', 'Installation Supervision', 'Restroom Installation', 'Delivery: Community Safe Room', 'Standard delivery']
                    if any(ignored_product in product_names for ignored_product in ignored_products):
                        return

                    mail_values = {
                        'subject': 'Shipment Confirmation for Storm Shelter',
                        'email_to': partner.email,
                        'body_html': (
                            f'<p>Dear {sales_order.partner_id.name},</p>'
                            f'<p>Thank you for your purchase of a tornado shelter. Your shelter {product_names} has been assigned a ship date. Please feel free to reach out to us via phone/text at (405)643-8110 or by replying to this email, if you have any questions.</p>'
    
                            f'<p>Expected ship date: {picking.scheduled_date} </p>'
    
                            # f'<p>Expected Delivery date: {picking.date_done}</p>'
    
                            f'<p>Delivery Address: {sales_order.partner_shipping_id.name}</p>'
                            f'<p>If address is incorrect please respond immediately and we will get it updated </p>'
                            
                            f'<p>Reminder: You will need equipment to unload the shelter at the time of delivery. if you have any questions about the type of equipment needed feel free to give me a call. "IF AN INSTALL TEAM IS MAKING YOUR DELIVERY PLEASE DISREGARD".'
                            
                            f'<p>Kind Regards,</p>'
                        ),
                    }
                    self.env['mail.mail'].create(mail_values).send()
                    picking.message_post(body=Markup(mail_values.get('body_html')), subject=mail_values.get('subject'))
                    # Mark as notification sent
                    picking.customer_hotshot = True


            if not sales_order or picking.customer_saia_mail or not picking.move_line_ids:
                return

            if picking.company_id.name == 'Survive-A-Storm' and \
                    sales_order.product_family == 'SAS - RESI' and \
                    sales_order.install_status == 'Shipped to customer' and \
                    picking.carrier_id.name == 'Saia' and \
                    picking.scheduled_date != False and \
                    picking.carrier_tracking_ref:

                if partner.email:

                    mail_values = {
                        'subject': 'Tracking number for your tornado shelter purchase',
                        'email_to': partner.email,
                        'body_html': (
                            f'Dear {partner.name}'
                            f'<p> Thank you for your purchase of a tornado shelter. Your shelter has been assigned a tracking number through Saia Freight Line. Please allow 24 to 48 hours after the scheduled pickup date for the tracking to update. Please feel free to reach out to us at (405)643 - 8110 or by replying to this email, if you have any questions.</p>'
    
                            f'<p>Expected ship date:{picking.scheduled_date} "Not a delivery date"</P>'
                            f'<p>PRO Tracking Number: {picking.carrier_tracking_ref}</p>'
                            f'<p>Delivery Address:{sales_order.partner_shipping_id.name}</p>'
    
                            f'<p> Please go to https: // www.saia.com / track and insert tracking information for updates.</p>'
    
                            f'<p>You can also text your tracking number to (470)539-8660 for updates via text.</p>'
                        ),
                    }
                    self.env['mail.mail'].create(mail_values).send()
                    picking.message_post(body=Markup(mail_values.get('body_html')), subject=mail_values.get('subject'))
                    picking.customer_saia_mail = True

            # ready for delivery

            if not sales_order or picking.ready_delivery_mail or not picking.move_line_ids:
                return

            # if picking.company_id.name == 'Survive-A-Storm':
            if picking.company_id.name == 'Survive-A-Storm' and \
                    sales_order.product_family == 'SAS - RESI' and \
                    sales_order.install_status == 'Ready for delivery' and \
                    picking.scheduled_date != False:
                if partner.email:
                    product_names = ", ".join(
                        picking.move_line_ids.mapped("product_id.name")
                    )
                    mail_values = {
                        'subject': 'Your Storm Shelter is Ready to Ship',
                        'email_to': partner.email,
                        'body_html': (
                            f'Hello {partner.name}'
                            f'<p>Your Survive-A-Storm shelter is ready to ship. Expected ship date is {picking.scheduled_date}, delivery can fall between 2-5 days after shipment. The third-party shipper will reach out to establish the delivery date and timeframe.</p>'

                            f'<p>if this time-frame will work with your schedule please confirm the following information. (WILL NEED TO BE CONFIRMED TO SHIP)</p>'

                            f'<p>Delivery Address: {sales_order.partner_shipping_id.name}</p>'
                            f'<p>Contact Information: {sales_order.partner_id.mobile}</p>'
                            f'<p>Shelter Model: {product_names}</p>'

                            f'<p>**If the shipping/delivery timeframe conflicts with your schedule, please reach out via email,text or phone 48 hrs before the expected shipment date.</p>'

                            f'<p>Jessica Kelly can be reached at (405)643-8110 or jessicak@redguard.com for scheduling.</p>'

                            f'Best Regards,'
                            f'<p>{sales_order.company_id.name}</p>'
                        ),
                    }
                    self.env['mail.mail'].create(mail_values).send()
                    picking.message_post(body=Markup(mail_values.get('body_html')), subject=mail_values.get('subject'))
                    picking.ready_delivery_mail = True


