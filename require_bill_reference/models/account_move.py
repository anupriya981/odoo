# # -*- coding: utf-8 -*-
# from odoo import models, fields, api, _
# from odoo.exceptions import ValidationError
#
# class AccountMove(models.Model):
#     _inherit = 'account.move'
#
#     def action_post(self):
#         for rec in self:
#             if rec.move_type == 'in_invoice' and not rec.ref:
#                 raise ValidationError(_("Please add Vendor Invoice Number before posting."))
#         return super(AccountMove, self).action_post()
