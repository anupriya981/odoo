from odoo import models, fields, api

class SampleRecord(models.Model):
    _name = 'sample.record'
    _inherit = ['reference.mixin']

    name = fields.Char(string="Name", required=True)
    reference = fields.Char(string="Reference", readonly=True)

    @api.model
    def create(self, vals):
        if not vals.get('reference'):
            vals['reference'] = self._generate_reference("SMP")
        return super().create(vals)
