# -*- coding: utf-8 -*-
from odoo import api, fields, models,_
from odoo.exceptions import ValidationError



class SaleOrder(models.Model):
    _inherit = 'sale.order'

    partner_name = fields.Char(compute='_compute_partner_name',)
    amount =  fields.Integer()
    application_id = fields.Many2one('education.application')
    # program_id = fields.One2many('')

    @api.depends('partner_name')
    def _compute_partner_name(self):
        print('hii')
        print(self)
        for rec in self:
            rec.partner_name = rec.partner_id.name

    # @api.constrains('amount')
    # def validate_rounding(self):
    #     print('hlo')
    #     for record in self:
    #         if record.amount_total <= record.amount:
    #             raise ValidationError(_("Total must greater then amount"))

    _check_amount = models.Constraint(
        'CHECK(amount >= 0 )',
        'amount cannot be negative.',
    )


    # # @api.onchange('partner_id')
        # # def _onchange_partner_name(self):
        # #     self.update({'partner_name' : 'Kiara'})
        # #
        # #
        # def action_confirm(self):
        #     print('test',self._onchange_partner_name)
        #     sale_order = self.search([('partner_id','=', self.partner_id.id),('state', '=', 'done')])
        #     print(sale_order)
        #     self.write({'partner_name' : 'Anupriya' })
        #
        #
        #









