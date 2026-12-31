# -*- coding: utf-8 -*-

from odoo import fields, models, api
import typing

if typing.TYPE_CHECKING:
    from odoo.addons.base.models.res_country import Country, CountryState


class ResPartner(models.Model):
    _inherit = 'res.partner'

    country_id: 'Country' = fields.Many2one(
        'res.country', string='Country',
        ondelete='restrict',
        default=lambda self: self.env.ref('base.us').id
    )
