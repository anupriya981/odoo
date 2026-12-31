from odoo import api, models

class ResUsers(models.Model):
    _inherit = "res.users"

    @api.model
    def get_salespersons(self):
        users = self.search_read(
            [('share', '=', False)],
            ['id', 'name']
        )
        return users