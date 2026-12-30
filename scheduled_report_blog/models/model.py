# -*- coding: utf-8 -*-
from odoo import api, fields, models,_
from odoo.exceptions import ValidationError
from datetime import date


class PermanentModel(models.Model):
    """ This model represents education.academic.year."""
    _name = 'permanent.model'
    _description = 'Permanent Model'


    name = fields.Char(string='Name', unique=True)
    dob = fields.Date(string=' Date', required=True)
