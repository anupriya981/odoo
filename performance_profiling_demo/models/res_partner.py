from odoo import models,fields
from odoo.tools.profiler import Profiler

class ResPartner(models.Model):
    _inherit = 'res.partner'

    partner_count = fields.Integer(
        string='Partner Count',
        compute='_compute_partner_count',
       store=False,
        )

    def _compute_partner_count(self):
      # Move search_count outside the loop — one query for all records
         count = self.env['res.partner'].search_count([])
         for record in self:
            record.partner_count = count

    def compute_data(self):
            with Profiler():
                for record in self:
                    record.value = self.env['res.partner'].search_count([])
