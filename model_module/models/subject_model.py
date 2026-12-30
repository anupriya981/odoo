# -*- coding: utf-8 -*-
from odoo import fields, models

class SubjectModel(models.Model):
    _name = 'subject.model'
    _description = 'Subject Model (Test)'

    name = fields.Char(string='Subject Name', required=True)
