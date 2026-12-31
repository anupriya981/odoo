# -*- coding: utf-8 -*-
from odoo import api, fields, models

class SaleOrder(models.Model):
    _inherit = 'sale.order'


    rental_service_task_ids = fields.One2many('project.task', 'rental_order_id', string="Rental Service Tasks")
    rental_service_task_count = fields.Integer(compute='_compute_rental_service_task_count', string="Service Task Count")

    @api.depends('rental_service_task_ids')
    def _compute_rental_service_task_count(self):
        for order in self:
            order.rental_service_task_count = len(order.rental_service_task_ids)

    def action_view_rental_service_tasks(self):
        self.ensure_one()
        return {
            'name': 'Rental Service Tasks',
            'type': 'ir.actions.act_window',
            'view_mode': 'list,form',
            'res_model': 'project.task',
            'domain': [('id', 'in', self.rental_service_task_ids.ids)],
            'context': {'default_partner_id': self.partner_id.id},
        }
