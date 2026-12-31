# -*- coding: utf-8 -*-
from odoo import api, fields, models


class StockWarehouse(models.Model):
    _inherit = 'stock.warehouse'

    sage_reference =fields.Char(string='Reference Reference')
    address =fields.Char(string='Address')
    city =fields.Char(string='City')
    state_id = fields.Many2one('res.country.state',string='State')

    contact_name = fields.Char(string='Contact Name')
    phone = fields.Char(string='Phone')
    email = fields.Char(string='Email')

    owned_or_rented = fields.Selection([('owned', 'Owned'),('rented', 'Rented')],string='Owned/Rented')
    mo_rent = fields.Char(string='Mo Rent')
    landlord = fields.Char(string='Landlord')
    utility_cos = fields.Char(string='Utility Co’s')
    waiver_signed = fields.Selection([('yes', 'Yes'),('no', 'No'),('n/a', 'N/A')])
    forklift = fields.Selection([('yes', 'Yes'),('no', 'No')])
    manned_unmanned = fields.Selection([('manned', 'Manned'),('unmanned', 'Unmanned')],string='Manned/Unmanned')
    power_unpowered = fields.Selection([('power', 'Power'),('unpowered', 'Unpowered')],string='Power/Unpowered')

    lot_size = fields.Char(string='Lot Size (Acres)')
    lease_expiration = fields.Char(string='Lease Expiration')

    assigned_user = fields.Many2one('res.users',string='Assigned User')