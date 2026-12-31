# -*- coding: utf-8 -*-
from odoo import fields, models

class ProjectTask(models.Model):
    _inherit = 'project.task'

    related_rental_line_id = fields.Many2one(
        'sale.order.line', 
        string='Rental Order Line', 
        copy=False
    )
    rental_order_id = fields.Many2one(
        'sale.order',
        string='Rental Order',
        copy=False
    )
