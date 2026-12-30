# -*- coding: utf-8 -*-

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class TeacherModel(models.Model):
    _name = 'teacher.model'
    _description = 'Teacher Model'


    name = fields.Char(' Name')
    email = fields.Char(string='Email', required=True, help='Student email address.')
    phone = fields.Char(string='Phone', help='Student contact number.')
    student_id = fields.Many2one('student.model',string='Student')
    subject_ids = fields.Many2many(
        'subject.model',
        string='Subjects'
    )
    permanent_id = fields.Many2one(
        'permanent.model',
        string='Permanent'
    )

    # _unique_name = models.Constraint(
    #     'UNIQUE(name)',
    #     'This name address is already registered!'
    # )
    _unique_name = models.Constraint(
        'UNIQUE(name)',
        'This name address is already registered!'
    )

    # @api.constrains('email')
    # def _check_unique_email(self):
    #     for record in self:
    #         if record.email:
    #             exists = self.search([
    #                 ('email', '=', record.email),
    #                 ('id', '!=', record.id),
    #             ], limit=1)
    #             if exists:
    #                 raise ValidationError(
    #                     "This email is already registered!"
    #                 )


    def action_print_message(self):
        print("Button clicked for teacher:", self.name)

