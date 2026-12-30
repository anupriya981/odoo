from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import date

class TransientModel(models.TransientModel):
    _name = 'transient.model'
    _description = 'Transient Model'

    name = fields.Char(string='Name', unique=True)
    dob = fields.Date(string=' Date Of Birth', required=True)
    age = fields.Integer(string=' Date', required=True)

    @api.constrains('dob')
    def _check_age_minimum(self):
        for record in self:
            if record.dob:
                age = (date.today() - record.dob).days / 365.25
                if age < 5:
                    raise ValidationError('Student must be at least 5 years old.')
