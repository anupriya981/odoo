# -*- coding: utf-8 -*-
from odoo import fields, models, api


class ResPartner(models.Model):
    _inherit = 'res.partner'


    sage_reference = fields.Char(string="Sage Reference")

