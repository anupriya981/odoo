# -*- coding: utf-8 -*-

from twilio.rest import Client
from odoo import models

class SmsSms(models.Model):
    _inherit = 'sms.sms'

    def _send_twilio_sms(self):
        account_sid = self.env['ir.config_parameter'].sudo().get_param('mail.twilio_account_sid')
        auth_token = self.env['ir.config_parameter'].sudo().get_param('twilio_sms_odoo.twilio_auth_token')
        phone = self.env['ir.config_parameter'].sudo().get_param('twilio_sms_odoo.twilio_phone')

        client = Client(account_sid, auth_token)

        for body, body_sms_records in self.grouped('body').items():
            picking = self.env['stock.picking'].browse(body_sms_records.mail_message_id.res_id)

            if picking.use_old_dominion_template or picking.use_saia_template or picking.ready_to_delivery_template:
                messages = [{
                    'content': picking.body,
                    'numbers': [{'number': sms.number, 'uuid': sms.uuid} for sms in body_sms_records],
                }]

            else:
                messages = [{
                    'content': body,
                    'numbers': [{'number': sms.number, 'uuid': sms.uuid} for sms in body_sms_records],
                }]

        # Send messages
        for message in messages:
            try:
                # Send message via Twilio
                message_sent = client.messages.create(
                    body=message['content'],
                    from_=phone,
                    to=message['numbers'][0]['number'],
                )

                # Fetch message details
                message_id = client.messages(message_sent.sid).fetch()

                # Update SMS records and create outgoing log entry
                sms = self.env['sms.sms'].sudo().search([('uuid', '=', message['numbers'][0]['uuid'])])
                outgoing_log = self.env['twilio.outgoing.log'].sudo().create(
                    {'api_response': message_id, 'status': message_id.status, 'message_id': message_id.sid,
                     'to_phone': message_id.to, 'body': message_id.body})
                sms.write({'state': 'sent', 'to_delete': True})
            except:

                # Handle exceptions (e.g., mobile number not verified)
                sms = self.env['sms.sms'].sudo().search([('uuid', '=', message['numbers'][0]['uuid'])])
                sms.write({'state': 'canceled'})
        return True

