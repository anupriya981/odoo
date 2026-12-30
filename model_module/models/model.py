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
    age = fields.Integer(
        string='Age',
        compute='_compute_age',
        store=True
    )
    teacher_ids = fields.One2many(
        'teacher.model',
        'permanent_id',
        string='Teachers'
    )

    # Many2many (simple test)
    subject_ids = fields.Many2many(
        'subject.model',
        string='Subjects'
    )

    # @api.depends('dob')
    # def _compute_age(self):
    #     """Compute age from date of birth."""
    #     for record in self:
    #         if record.dob:
    #             record.age = int((date.today() - record.dob).days / 365.25)  # More accurate
    #         else:
    #             record.age = 0