from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError

class WarrantyRequestLine(models.Model):
    _name = "warranty.request.line"
    _description = "Warranty Request Line"
    _order = 'warranty_id, sequence, id'

    _sql_constraints = [
        ('accountable_required_fields',
         "CHECK(display_type IS NOT NULL OR (product_id IS NOT NULL AND product_uom_qty > 0))",
         "Missing required fields on accountable warranty request line."),
        ('non_accountable_null_fields',
         "CHECK(display_type IS NULL OR (product_id IS NULL AND product_uom_qty = 0))",
         "Forbidden values on non-accountable warranty request line"),
    ]

    warranty_id = fields.Many2one('warranty.request', string="Warranty Reference", ondelete="cascade")
    sequence = fields.Integer(
        string="Sequence",
        help="Gives the sequence order when displaying a list of lines.",
        default=10)
    product_id = fields.Many2one(
        comodel_name='product.product',
        check_company=True)
    name = fields.Text(
        string="Description",
        translate=True,
        required=True,
    )
    product_uom_id = fields.Many2one(
        'uom.uom', 'Unit of Measure',
        compute='_compute_product_uom_id', store=True, readonly=False, precompute=True)
    product_uom_qty = fields.Float(
        string='Quantity',
        digits='Product Unit of Measure',
        default=1)
    display_type = fields.Selection([
        ('line_section', "Section"),
        ('line_note', "Note")], default=False)

    @api.depends('product_id')
    def _compute_product_uom_id(self):
        for line in self:
            if line.product_id:
                line.product_uom_id = line.product_id.uom_id

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('display_type', self.default_get(['display_type']).get('display_type')):
                vals.update({
                    'product_id': False,
                    'product_uom_qty': 0,
                    'product_uom_id': False
                })
        return super().create(vals_list)

    def write(self, values):
        if 'display_type' in values and self.filtered(lambda line: line.display_type != values.get('display_type')):
            raise UserError(
                _("You cannot change the type of a line. Instead you should delete the current line and create a new line of the proper type."))
        return super().write(values)
