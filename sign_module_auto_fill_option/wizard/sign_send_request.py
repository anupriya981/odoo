# -*- coding: utf-8 -*-

from odoo import _, api, models, fields, Command
from odoo.exceptions import ValidationError
from odoo.http import request


class SignSendRequest(models.TransientModel):
    _inherit = 'sign.send.request'

    record_model_id = fields.Many2one('ir.model')
    record_id = fields.Char()
    lead_id = fields.Many2one('crm.lead', string="CRM Lead")

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        lead = False
        reference_doc = res.get('reference_doc') or self.env.context.get('default_reference_doc')
        if reference_doc:
            if isinstance(reference_doc, models.BaseModel) and reference_doc._name == 'crm.lead':
                lead = reference_doc
            elif isinstance(reference_doc, str) and reference_doc.startswith('crm.lead,'):
                try:
                    lead_id = int(reference_doc.split(',')[1])
                    lead = self.env['crm.lead'].sudo().browse(lead_id).exists()
                except Exception:
                    pass
        template_id = res.get('template_id') or self.env.context.get('default_template_id')
        if not lead and template_id:
            template = self.env['sign.template'].sudo().browse(template_id)
            if template.lead_id:
                lead = template.lead_id
            elif template.record_model_id and template.record_model_id.model == 'crm.lead' and template.record_id:
                try:
                    lead = self.env['crm.lead'].sudo().browse(int(template.record_id)).exists()
                except Exception:
                    pass
        if not lead:
            active_model = self.env.context.get('active_model')
            active_id = self.env.context.get('active_id')
            if active_model == 'crm.lead' and active_id:
                lead = self.env['crm.lead'].sudo().browse(active_id).exists()

        if lead:
            res['lead_id'] = lead.id
            if lead.user_id and lead.user_id.partner_id:
                res['signer_id'] = lead.user_id.partner_id.id
        return res

    def create_request(self):
        orig_reference_doc = self.reference_doc
        if self.reference_doc:
            model_name = self.reference_doc._name
            record_id = self.reference_doc.id
            # Search for the ir.model record with the given model name
            model = self.env['ir.model'].search([('model', '=', model_name)], limit=1)
            self.record_model_id = model.id
            self.record_id = record_id
        elif  self.template_id.record_model_id and self.template_id.record_id:
            self.record_model_id = self.template_id.record_model_id.id
            self.record_id = self.template_id.record_id
            rec = self.env[self.template_id.record_model_id.model].browse(int(self.template_id.record_id))
            self.reference_doc = rec
        elif  self.record_model_id and self.record_id:
            rec = self.env[self.record_model_id.model].browse(int(self.record_id))
            self.reference_doc = rec
        else:
            self.record_model_id = False
            self.record_id = False
            self.reference_doc = False

        lead = False
        if self.reference_doc and self.reference_doc._name == 'crm.lead':
            lead = self.reference_doc
        elif self.template_id and hasattr(self.template_id, 'lead_id') and self.template_id.lead_id:
            lead = self.template_id.lead_id
        elif self.template_id and self.template_id.record_model_id and self.template_id.record_model_id.model == 'crm.lead' and self.template_id.record_id:
            try:
                lead = self.env['crm.lead'].sudo().browse(int(self.template_id.record_id)).exists()
            except Exception:
                pass
        elif self.record_model_id and self.record_model_id.model == 'crm.lead' and self.record_id:
            try:
                lead = self.env['crm.lead'].sudo().browse(int(self.record_id)).exists()
            except Exception:
                pass
        if lead:
            self.lead_id = lead.id
            if lead.user_id and lead.user_id.partner_id:
                self.signer_id = lead.user_id.partner_id.id
        else:
            self.lead_id = False

        template_id = self.template_id.id
        if self.signers_count:
            signers = [{'partner_id': signer.partner_id.id, 'role_id': signer.role_id.id,
                        'mail_sent_order': signer.mail_sent_order} for signer in self.signer_ids]
        else:
            signers = [{'partner_id': self.signer_id.id, 'role_id': self.env.ref('sign.sign_item_role_default').id,
                        'mail_sent_order': self.signer_ids.mail_sent_order}]
        cc_partner_ids = self.cc_partner_ids.ids
        reference = self.filename
        subject = self.subject
        message = self.message_cc
        # message_cc = self.message_cc
        attachment_ids = self.attachment_ids
        reference_doc = None
        if self.reference_doc:
            reference_doc = f"{self.reference_doc._name},{self.reference_doc.id}"
        sign_request = self.env['sign.request'].create({
            'template_id': template_id,
            'request_item_ids': [Command.create({
                'partner_id': signer['partner_id'],
                'role_id': signer['role_id'],
                'record_model_id': self.record_model_id.id,
                'record_id': str(self.record_id),
                'mail_sent_order': signer['mail_sent_order'],
            }) for signer in signers],
            'reference': reference,
            'subject': subject,
            'message': message,
            # 'message_cc': message_cc,
            'attachment_ids': [Command.set(attachment_ids.ids)],
            'validity': self.validity,
            'reminder': self.reminder,
            'reference_doc': reference_doc,
        })
        sign_request.message_subscribe(partner_ids=cc_partner_ids)
        self.reference_doc = orig_reference_doc
        return sign_request

    @api.onchange('template_id')
    def _onchange_template_id(self):
        """While Changing Template,the details from 'reference_doc' will be  updated to Record model ID and Record ID fields"""
        if self.reference_doc:
            model_name = self.reference_doc._name
            record_id = self.reference_doc.id

            # Search for the ir.model record with the given model name
            model = self.env['ir.model'].search([('model', '=', model_name)], limit=1)
            self.record_model_id = model.id
            self.record_id = record_id
        elif self.template_id.record_model_id and self.template_id.record_id:
            self.record_model_id = self.template_id.record_model_id.id
            self.record_id = self.template_id.record_id
            rec = self.env[self.template_id.record_model_id.model].browse(int(self.template_id.record_id))
            self.reference_doc = rec
        else:
            self.record_model_id = False
            self.record_id = False

        # Assign mail_sent_order and enable Sign order
        self.set_sign_order = True
        # order_counter = 2  # start from 2 (since user always gets 1)
        # for signer in self.signer_ids:
        #     if signer.role_id.name == 'User':
        #         signer.mail_sent_order = 1
        #     else:
        #         signer.mail_sent_order = order_counter
        #         order_counter += 1

        lead = False
        if self.reference_doc and self.reference_doc._name == 'crm.lead':
            lead = self.reference_doc
        elif self.template_id and hasattr(self.template_id, 'lead_id') and self.template_id.lead_id:
            lead = self.template_id.lead_id
        elif self.template_id and self.template_id.record_model_id and self.template_id.record_model_id.model == 'crm.lead' and self.template_id.record_id:
            try:
                lead = self.env['crm.lead'].sudo().browse(int(self.template_id.record_id)).exists()
            except Exception:
                pass
        elif self.record_model_id and self.record_model_id.model == 'crm.lead' and self.record_id:
            try:
                lead = self.env['crm.lead'].sudo().browse(int(self.record_id)).exists()
            except Exception:
                pass
        if lead:
            self.lead_id = lead.id
            if lead.user_id and lead.user_id.partner_id:
                self.signer_id = lead.user_id.partner_id.id
        else:
            self.lead_id = False

    def _get_default_signer(self):
        lead = False
        if self.reference_doc and self.reference_doc._name == 'crm.lead':
            lead = self.reference_doc
        elif self.template_id and hasattr(self.template_id, 'lead_id') and self.template_id.lead_id:
            lead = self.template_id.lead_id
        elif self.template_id and self.template_id.record_model_id and self.template_id.record_model_id.model == 'crm.lead' and self.template_id.record_id:
            try:
                lead = self.env['crm.lead'].sudo().browse(int(self.template_id.record_id)).exists()
            except Exception:
                pass
        elif self.record_model_id and self.record_model_id.model == 'crm.lead' and self.record_id:
            try:
                lead = self.env['crm.lead'].sudo().browse(int(self.record_id)).exists()
            except Exception:
                pass

        if lead and lead.user_id and lead.user_id.partner_id:
            return lead.user_id.partner_id.id

        return super()._get_default_signer()

    @api.depends('template_id', 'set_sign_order', 'template_id.sign_item_ids')
    def _compute_signer_ids(self):
        super()._compute_signer_ids()
        for wiz in self:
            lead = False
            if wiz.reference_doc and wiz.reference_doc._name == 'crm.lead':
                lead = wiz.reference_doc
            elif wiz.template_id and hasattr(wiz.template_id, 'lead_id') and wiz.template_id.lead_id:
                lead = wiz.template_id.lead_id
            elif wiz.template_id and wiz.template_id.record_model_id and wiz.template_id.record_model_id.model == 'crm.lead' and wiz.template_id.record_id:
                try:
                    lead = self.env['crm.lead'].sudo().browse(int(wiz.template_id.record_id)).exists()
                except Exception:
                    pass
            elif wiz.record_model_id and wiz.record_model_id.model == 'crm.lead' and wiz.record_id:
                try:
                    lead = self.env['crm.lead'].sudo().browse(int(wiz.record_id)).exists()
                except Exception:
                    pass

            if lead and lead.user_id and lead.user_id.partner_id:
                if wiz.signer_ids:
                    wiz.signer_ids[0].partner_id = lead.user_id.partner_id.id

class SignRequestItem(models.Model):
    _inherit = 'sign.request.item'

    record_model_id = fields.Many2one('ir.model')
    record_id = fields.Char()


class SignLog(models.Model):
    _inherit = 'sign.log'

    record_model_id = fields.Many2one('ir.model')
    record_id = fields.Char()

    # def _prepare_vals_from_item(self, request_item):
    #     sign_request = request_item.sign_request_id
    #     # NOTE: We update request_item.latitude/longitude when the request_item is opened and not 'completed'/'refused'
    #     # And If the signer accepted the browser geolocation request, the coordinates will be more precise.
    #     # We should forcely use the GeoIP ones only if the request_item is 'completed'/'refused'
    #     latitude = 0.0
    #     longitude = 0.0
    #     if request:
    #         latitude = (
    #                     request.geoip.location.latitude or 0.0) if request_item.state != 'sent' else request_item.latitude
    #         longitude = (
    #                     request.geoip.location.longitude or 0.0) if request_item.state != 'sent' else request_item.longitude
    #     return dict(
    #         sign_request_item_id=request_item.id,
    #         sign_request_id=sign_request.id,
    #         request_state=sign_request.state,
    #         latitude=latitude,
    #         longitude=longitude,
    #         partner_id=request_item.partner_id.id,
    #         token=request_item.access_token,
    #         record_model_id=request_item.record_model_id.id,
    #         record_id=request_item.record_id,
    #     )
    #
    # def _prepare_vals_from_request(self, sign_request):
    #     return dict(
    #         sign_request_id=sign_request.id,
    #         request_state=sign_request.state,
    #         latitude=(request.geoip.location.latitude or 0.0) if request else 0.0,
    #         longitude=(request.geoip.location.longitude or 0.0) if request else 0.0,
    #         partner_id=self.env.user.partner_id.id if not self.env.user._is_public() else None,
    #         # record_model_id=record_model,
    #         # record_id=target_model.browse(self.record_id.id),
    #     )
