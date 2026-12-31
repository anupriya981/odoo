# -*- coding: utf-8 -*-
# from odoo import models, fields, api, _
# from odoo.exceptions import ValidationError
#
#
# class SignItemType(models.Model):
#     _inherit = "sign.item.type"
#     _description = "Signature Item Type"

    # @api.constrains('auto_field')
    # def _check_auto_field_exists(self):
    #     """Ensures that auto_field is a valid field name in dev.loan.loan"""
    #     print('loan module')
    #     loan_model = self.env['dev.loan.loan']
    #     lead_fields = loan_model._fields
    #
    #     for record in self:
    #         if record.auto_field and record.auto_field not in lead_fields:
    #             raise ValidationError(_("Invalid field name: %s. It must be a field in dev.loan.loan.") % record.auto_field)
