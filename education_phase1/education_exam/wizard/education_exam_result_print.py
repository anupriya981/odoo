# -*- coding: utf-8 -*-
###############################################################################
#
#    Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2026-TODAY Cybrosys Technologies(
#    <https://www.cybrosys.com>).
#    Author: Cybrosys Techno Solutions(<https://www.cybrosys.com>)
#
#    This program is under the terms of the Odoo Proprietary License v1.0 (
#    OPL-1)
#    It is forbidden to publish, distribute, sublicense, or sell copies of the
#    Software or modified copies of the Software.
#
#    THE SOFTWARE IS PROVIDED “AS IS”, WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
#    IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
#    FITNESS FOR A PARTICULAR PURPOSE AND NON INFRINGEMENT. IN NO EVENT SHALL
#    THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,DAMAGES OR OTHER
#    LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE,ARISING
#    FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
#    DEALINGS IN THE SOFTWARE.
#
###############################################################################

from odoo import api, fields, models, _
from odoo.exceptions import UserError


class EducationExamResultPrint(models.TransientModel):
    """Wizard that prints the results of an exam."""

    _name = 'education.exam.result.print'
    _description = "Exam Result Print"

    exam_id = fields.Many2one(
        comodel_name="education.exam",
        string="Exam",
        help="Examination to print results for.",
    )
    result_ids = fields.Many2many(
        comodel_name="education.exam.result",
        string="Results",
        help="Result lines selected for printing.",
    )
    subject_id = fields.Many2one(
        comodel_name="education.subject",
        string="Subject",
        domain="[('id', 'in', subject_ids)]",
        help="Print only this subject. Leave empty for all subjects.",
    )
    subject_ids = fields.Many2many(
        comodel_name="education.subject",
        string="Subjects",
        help="Subjects that have results in the selection, to choose from.",
    )
    enrollment_id = fields.Many2one(
        comodel_name="education.enrollment",
        string="Student",
        domain="[('id', 'in', enrollment_ids)]",
        help="Print only this student. Leave empty for all students.",
    )
    enrollment_ids = fields.Many2many(
        comodel_name="education.enrollment",
        string="Students",
        help="Students that have results in the selection, to choose from.",
    )

    @api.onchange("subject_id")
    def _onchange_subject_id(self):
        """Choosing a subject clears the student."""
        if self.enrollment_id and self.subject_id:
            self.enrollment_id = False

    @api.onchange("enrollment_id")
    def _onchange_enrollment_id(self):
        """Choosing a student clears the subject."""
        if self.subject_id and self.enrollment_id:
            self.subject_id = False

    def action_print_result(self):
        """Print the results of one student, one subject or the whole exam."""
        if self.enrollment_id:
            return self.env.ref(
                "education_exam.action_report_exam_results_student"
            ).with_context(
                active_enrollment_id=self.enrollment_id.id
            ).report_action(self.exam_id, config=False)
        if self.subject_id:
            return self.env.ref(
                "education_exam.action_report_exam_results_subject"
            ).with_context(
                active_subject_id=self.subject_id.id
            ).report_action(self.exam_id, config=False)
        return self.env.ref(
                "education_exam.action_report_exam_results_tabulation"
            ).with_context(
                active_subject_id=self.subject_id.id
            ).report_action(self.exam_id, config=False)
