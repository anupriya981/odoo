from odoo import models, tools

class ProductTemplate(models.Model):
    _inherit = 'product.template'

    @tools.ormcache('product_name')
    def get_product_by_name(self, product_name):
        """
        Cache product search results by name.
        The cache key is generated from the product_name parameter.
        """
        print('hlo.............................................')
        return self.search([('name', '=', product_name)], limit=1)

