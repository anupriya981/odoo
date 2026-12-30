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
"""Unit tests for the scholarship reports (SQL views and PDF summary)."""

from odoo import fields
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestScholarshipReports(TransactionCase):
    """Tests of the scholarship SQL reports and the summary PDF."""

    @classmethod
    def setUpClass(cls):
        """Create the students, scholarship and applications used by the
        tests.
        """
        super().setUpClass()
        cls.year = cls.env["education.academic.year"].create({
            "name": "Scholarship Report Year",
            "code": "SRY26",
            "date_start": "2026-01-01",
            "date_end": "2026-12-31",
        })
        dept = cls.env["education.department"].create(
            {"name": "SR Dept", "code": "SRD"})
        program = cls.env["education.program"].create({
            "name": "SR Program", "code": "SRP", "department_id": dept.id})
        edu_class = cls.env["education.class"].create({
            "section": "A",
            "academic_year_id": cls.year.id,
            "program_id": program.id,
        })

        def _enrollment(first_name, email):
            """Create an enrollment through the application workflow."""
            app = cls.env["education.application"].create({
                "first_name": first_name,
                "date_of_birth": "2000-06-15",
                "gender": "male",
                "email": email,
                "phone": "9999999999",
                "academic_year_id": cls.year.id,
                "program_id": program.id,
            })
            app.action_submit()
            app.action_approve()
            enrollment = app.enrollment_id
            enrollment.write({"class_id": edu_class.id})
            return enrollment

        cls.enr1 = _enrollment("Sam", "sam.sr@test.com")
        cls.enr2 = _enrollment("Tina", "tina.sr@test.com")
        cls.scholarship = cls.env["education.scholarship"].create({
            "name": "Report Merit Award",
            "scholarship_type": "merit",
            "amount": 1000.0,
            "available_scholarships": 2,
            "academic_year_id": cls.year.id,
            "start_date": fields.Date.today(),
        })
        Application = cls.env["education.scholarship.application"]
        cls.app_approved = Application.create({
            "student_id": cls.enr1.id,
            "scholarship_id": cls.scholarship.id,
            "family_income": 20000.0,
        })
        cls.app_rejected = Application.create({
            "student_id": cls.enr2.id,
            "scholarship_id": cls.scholarship.id,
            "family_income": 90000.0,
        })
        cls.app_approved.action_approve()
        cls.app_rejected.write({"state": "rejected"})
        cls.env.flush_all()

    def test_application_report(self):
        """The application report counts approved amounts and approval rate.
        """
        Report = self.env["education.scholarship.report.application"]
        rows = Report._read_group(
            [("scholarship_id", "=", self.scholarship.id)], [],
            ["approved_amount:sum", "approval_rate:avg", "__count"])
        approved_amount, approval_rate, count = rows[0]
        self.assertEqual(count, 2)
        self.assertEqual(approved_amount, 1000.0)
        self.assertEqual(approval_rate, 50.0)

    def test_utilisation_report(self):
        """The utilisation report counts applications, awards and seats left.
        """
        row = self.env["education.scholarship.report.utilisation"].search(
            [("scholarship_id", "=", self.scholarship.id)])
        self.assertEqual(len(row), 1)
        self.assertEqual(row.applications, 2)
        self.assertEqual(row.approved_count, 1)
        self.assertEqual(row.rejected_count, 1)
        self.assertEqual(row.seats_left, 1)
        self.assertEqual(row.utilisation, 50.0)
        self.assertEqual(row.approved_amount, 1000.0)

    def test_disbursement_report(self):
        """The disbursement report shows the billed and disbursed amounts."""
        rows = self.env["education.scholarship.report.disbursement"].search(
            [("scholarship_id", "=", self.scholarship.id)])
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows.amount_billed, 1000.0)
        self.assertEqual(rows.amount_disbursed, 0.0)

    def test_summary_report_values_and_render(self):
        """The summary PDF builds its figures and renders."""
        values = self.env[
            "report.education_scholarship.scholarship_summary"
        ]._get_report_values(self.scholarship.ids)
        summary = values["summary"][self.scholarship.id]
        self.assertEqual(summary["total"], 2)
        self.assertEqual(summary["approved"], 1)
        self.assertEqual(summary["rejected"], 1)
        self.assertEqual(summary["approval_rate"], 50.0)
        self.assertEqual(summary["seats_left"], 1)
        self.assertEqual(len(summary["awardees"]), 1)
        html, _fmt = self.env["ir.actions.report"]._render_qweb_html(
            "education_scholarship.scholarship_summary",
            self.scholarship.ids)
        self.assertIn(b"Scholarship Summary Report", html)
