# -*- coding: utf-8 -*-
###############################################################################
#
#    Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2026-TODAY Cybrosys Technologies(<https://www.cybrosys.com>).
#    Author: Cybrosys Techno Solutions(<https://www.cybrosys.com>)
#
#    This program is under the terms of the Odoo Proprietary License v1.0 (OPL-1)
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
"""
LMS Lesson model (S7-T02)
==========================
education.lms.lesson — individual learning unit inside a course.
"""
from odoo import models, fields


class EducationLmsLesson(models.Model):
    """A single lesson (video, PDF, slide or URL) belonging to a course."""

    _name = "education.lms.lesson"
    _description = "LMS Lesson"
    _order = "course_id, sequence"
    _rec_name = "title"

    course_id = fields.Many2one(
        "education.lms.course",
        string="Course",
        required=True,
        ondelete="cascade",
        index=True,
    )
    title = fields.Char(string="Lesson Title", required=True)
    lesson_type = fields.Selection(
        selection=[
            ("video", "Video"),
            ("pdf", "PDF"),
            ("slide", "Slide"),
            ("url", "URL"),
        ],
        string="Type",
        default="video",
        required=True,
    )
    content_url = fields.Char(string="Content URL")
    sequence = fields.Integer(string="Sequence", default=10)
    duration_mins = fields.Integer(string="Duration (mins)", default=0)
    active = fields.Boolean(string="Active", default=True)
