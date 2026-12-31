from odoo import fields, models


class ProjectTask(models.Model):
    _inherit = 'project.task'

    warehouse_id = fields.Many2one(
        'stock.warehouse',
        related='sale_line_id.warehouse_id',
        string='Warehouse',
        store=True,
        readonly=True
    )
