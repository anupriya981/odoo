from odoo import models, api


class StockWarehouse(models.Model):
    _inherit = "stock.warehouse"

    @api.model
    def get_yards(self):
        return self.search_read(
            [("company_id", "in", self.env.companies.ids)],
            ["id", "name", "code"]
        )
