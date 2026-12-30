from odoo import models, fields, Command

class SchoolClass(models.Model):
    _name = "school.class"
    _description = "School Class"

    name = fields.Char(string="Class Name", required=True)
    student_ids = fields.One2many("school.student", "class_id", string="Students")
    # monitor_id = fields.Many2one("school.student", string="Class Monitor")

    # def action_add_student(self):
    #     self.ensure_one()
    #     self.env['school.student'].create({
    #         'name': 'anupriya',
    #         'age': 20,
    #         'class_id': self.id,
    #     })
    # def action_add_student(self):
    #     if self.student_ids:
    #         self.student_ids.write({
    #             'name': 'anupriya',
    #             'age': 20,
    #         })
    # def action_add_student(self):
    #     if self.student_ids:
    #         self.update({
    #             'name': 'anu'
    #         })
    #

    # def action_add_student(self):
    #     self.ensure_one()
    #     if self.student_ids:
    #         first_student = self.student_ids[0]
    #         class_4 = self.env['school.class'].browse(2)
    #         # first_student.unlink()
    #
    #         self.write({
    #             'student_ids': [Command.unlink(first_student.id)]
    #         })
    #         class_4.write({
    #             'student_ids': [Command.link(first_student.id)]
    #         })
    #

    def action_add_student(self):
        if self.student_ids:
            self.write({"student_ids": [fields.Command.set()]})

