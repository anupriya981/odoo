from odoo import models, fields, tools

import logging
_logger = logging.getLogger(__name__)

class ProductTemplate(models.Model):
    _inherit = 'product.template'

    @tools.ormcache('product_name')
    def get_product_by_name(self, product_name):
        _logger.info(f'Cache MISS: {product_name}')
        return self.search([('name', '=', product_name)], limit=1)

