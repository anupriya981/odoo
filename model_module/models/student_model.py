# -*- coding: utf-8 -*-

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class StudentModel(models.Model):
        _name = 'student.model'
        _inherits = {'teacher.model': 'teacher'}
        _description = 'Student Model'


        teacher = fields.Many2one('teacher.model', string='name', auto_join=True,
                                              index=True, ondelete="cascade", required=True)
        student = fields.Char(string='Student Model')

        def action_print_message(self):
            print(self)