from odoo import models, fields, api


class PurchaseOrder(models.Model):

    _inherit = 'purchase.order'

    hide_create_bill = fields.Boolean(compute="_hide_create_bill")

    def _hide_create_bill(self):
        for rec in self:
            rec.hide_create_bill = not(self.env.user.has_group(
                'purchase.group_purchase_manager'
            ))
            print(rec.hide_create_bill)
