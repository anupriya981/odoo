# -*- coding: utf-8 -*-
from odoo import models, fields


class SchoolStudent(models.Model):
    _name = "school.student"
    _description = "School Student"

    name = fields.Char(string="Student Name", required=True)
    age = fields.Integer(string="Age")

    class_id = fields.Many2one(
        "school.class",
        string="Class"
    )
    hobby_ids = fields.One2many(
        "school.hobby",
        "student_id",
        string="Hobbies"
    )

    def action_button(self):
        self.ensure_one()
        # Direct ORM create method
        self.env['school.hobby'].create({
            'name': 'Hobby via Create',
            'description': 'Created using self.env.create()',
            'student_id': self.id,
        })
        # self.write({
        #     'hobby_ids': [fields.Command.create({
        #         'name': 'New Hobby',
        #         'description': 'Added via Command.create'
        #     })]
        # })
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Hobby Added',
                'message': f'A new hobby was added for {self.name}',
                'sticky': False,
            }
        }


class SchoolStudentHobby(models.Model):
    _name = "school.hobby"
    _description = "Student Hobby"

    name = fields.Char(string="Hobby Name", required=True)
    description = fields.Text(string="Description")
    student_id = fields.Many2one("school.student", string="Student")
        
