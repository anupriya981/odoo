# -*- coding: utf-8 -*-
from odoo import api, fields, models


class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    task_state = fields.Selection(
        selection='_selection_task_state',
        string='Task Status',
        compute='_compute_task_state',
        store=True,
    )

    def _selection_task_state(self):
        return self.env['project.task']._fields['state'].selection

    @api.depends('task_id', 'task_id.state')
    def _compute_task_state(self):
        for line in self:
            line.task_state = line.task_id.state if line.task_id else False

            if line.task_id and line.task_id.state == '1_done':
                line.qty_delivered = line.product_uom_qty
