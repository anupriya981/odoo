from odoo import models, fields


class PurchaseOrder(models.Model):
   _inherit = 'purchase.order'

   def button_approve(self):
       result = super().button_approve()
       #
       # for order in self:
       #     order.message_post(
       #         body=(
       #             f"Purchase Order approved by "
       #             f"{self.env.user.name} on "
       #             f"{fields.Datetime.now()}"
       #         )
       #     )
       # return result
