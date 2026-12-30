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
"""Scholarship Application Submitted Criteria Model."""

from odoo import fields, models


class EducationScholarshipApplicationCriteria(models.Model):
    """Submitted criteria values and supporting documents for a scholarship
    application."""

    _name = "education.scholarship.application.criteria"
    _description = "Scholarship Application Submitted Criteria"

    # --- Basic Fields ---
    student_value = fields.Char(
        string="Submitted Value",
        required=True,
        help="Value submitted by the applicant for this criterion.",
    )

    # --- Relational Fields ---
    application_id = fields.Many2one(
        "education.scholarship.application",
        string="Application",
        required=True,
        ondelete="cascade",
        help="Scholarship application linked to this criteria record.",
    )
    eligibility_criteria_id = fields.Many2one(
        "education.scholarship.eligibility.criteria",
        string="Eligibility Criterion",
        required=True,
        help="Eligibility rule being evaluated.",
    )
    document_ids = fields.Many2many(
        "ir.attachment",
        string="Supporting Documents",
        help="Supporting documents uploaded for this criterion.",
    )
    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Institution",
        related="application_id.company_id",
        help="Educational institution or company owning this record.",
    )
