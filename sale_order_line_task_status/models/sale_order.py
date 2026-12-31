# -*- coding: utf-8 -*-
from odoo import api, fields, models


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    task_state_summary = fields.Char(
        string='Task Status',
        compute='_compute_task_state_summary',
        store=True,
    )

    @api.depends('order_line.task_state')
    def _compute_task_state_summary(self):
        for order in self:
            lines = order.order_line.filtered('task_id')
            if not lines:
                order.task_state_summary = False
                continue
            selection = dict(lines[0]._fields['task_state']._description_selection(lines[0].env))
            order.task_state_summary = ', '.join(
                selection.get(line.task_state, line.task_state) for line in lines
            )