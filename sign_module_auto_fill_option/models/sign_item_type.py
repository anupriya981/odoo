# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class SignItemType(models.Model):
    _inherit = "sign.item.type"

    auto_field_custom = fields.Char(string="Auto-fill Custom Field", groups='sign.group_sign_manager',
                             help="Technical name of the field on the selected model to auto-complete this signature field at the time of signature.")
    model_id = fields.Many2one('ir.model', string="Model")
    auto_field_is_float = fields.Boolean(string="Auto Value Float Field")
    auto_field_is_days = fields.Boolean(string="Auto Value is Days")
    auto_field_selection_value = fields.Char(string="Selection Value", groups='sign.group_sign_manager',
                                             help="The specific value of the field that will trigger this checkbox to be checked.")

    @api.constrains('auto_field')
    def _check_auto_field_exists(self):
        checkbox_types = self.filtered(lambda t: t.item_type == 'checkbox')
        other_types = self - checkbox_types

        for sign_type in checkbox_types:
            if sign_type.auto_field and sign_type.model_id.model:
                record = self.env[sign_type.model_id.model]
                try:
                    auto_field_value = record.mapped(sign_type.auto_field)
                except KeyError:
                    auto_field_value = None
                if auto_field_value is None:
                    raise ValidationError(_("Malformed expression: %(exp)s", exp=sign_type.auto_field))

        if other_types:
            super(SignItemType, other_types)._check_auto_field_exists()
