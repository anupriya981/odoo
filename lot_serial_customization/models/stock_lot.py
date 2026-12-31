# -*- coding: utf-8 -*-
from odoo import models, fields


class StockLot(models.Model):
    _inherit = 'stock.lot'

    frp = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No'),
    ], string='FRP')

    psi_rating = fields.Selection([
        ('1_psi', '1 PSI'),
        ('5_psi_150_msec', '5 PSI/150 MSEC'),
        ('5_psi_200_msec', '5 PSI/200 MSEC'),
        ('8_psi_50_msec', '8 PSI/50 MSEC'),
        ('8_psi_200_msec', '8 PSI/200 MSEC'),
        ('10_psi_200_msec', '10 PSI/200 MSEC'),
    ], string='PSI Rating')
