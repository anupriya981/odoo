from odoo import models,api,fields
from odoo.exceptions import UserError

class SaleOrder(models.Model):
    _inherit = 'sale.order'


    # partner_id = fields.Many2one(
    #     'res.partner',
    #     ondelete='restrict'
    # )

    # def unlink(self):
    #     for order in self:
    #         if order.state == 'sale':
    #             raise UserError(
    #                 "You cannot delete a confirmed Sales Order......"
    #             )
    #     return super().unlink()
    # @api.ondelete(at_uninstall=False)
    # def _check_before_delete(self):
    #     for record in self:
    #         if record.state == 'sale':
    #             raise UserError(
    #                 "Confirmed Sales Orders cannot be deleted.abcdefchj")



