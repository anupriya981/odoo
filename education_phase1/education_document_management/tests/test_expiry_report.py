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
"""Tests — Expiry Report (menu, views, days left, daily status refresh)."""

from datetime import timedelta

from odoo import fields
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestExpiryReport(TransactionCase):
    """Tests of the Expiry Report menu, views, days left and refresh."""

    @classmethod
    def setUpClass(cls):
        """Create the application and document type used by the tests."""
        super().setUpClass()
        year = cls.env["education.academic.year"].create({
            "name": "Expiry Report Year",
            "code": "ERY26",
            "date_start": "2026-01-01",
            "date_end": "2026-12-31",
        })
        dept = cls.env["education.department"].create(
            {"name": "ER Dept", "code": "ERD"})
        program = cls.env["education.program"].create({
            "name": "ER Program", "code": "ERP", "department_id": dept.id})
        cls.application = cls.env["education.application"].create({
            "first_name": "Report",
            "date_of_birth": "2000-06-15",
            "gender": "male",
            "email": "expiry.report@test.com",
            "phone": "9999999999",
            "academic_year_id": year.id,
            "program_id": program.id,
        })
        cls.doc_type = cls.env["education.document.type"].create({
            "name": "Expiry Report Type",
            "code": "ER_TYPE",
            "expiry_alert_days": 30,
        })

    def _doc(self, days):
        """Create a document of the test type expiring in ``days`` days."""
        return self.env["education.document"].create({
            "application_id": self.application.id,
            "document_type_id": self.doc_type.id,
            "expiry_date": fields.Date.today() + timedelta(days=days),
        })

    def test_menu_moved_to_reporting(self):
        """The Expiry Report menu lives under Reporting."""
        menu = self.env.ref(
            "education_document_management.education_document_menu_expiring")
        self.assertEqual(menu.name, "Expiry Report")
        self.assertEqual(
            menu.parent_id,
            self.env.ref("education_core.menu_education_student_reporting"))
        self.assertFalse(self.env.ref(
            "education_document_management.menu_education_documents_root",
            raise_if_not_found=False))

    def test_action_opens_on_the_line_chart(self):
        """The report action starts on the line chart."""
        action = self.env.ref(
            "education_document_management."
            "education_document_action_expiring")
        modes = action.view_mode.split(",")
        self.assertEqual(modes[:4], ["graph", "kanban", "pivot", "list"])
        bound = {v.view_mode: v.view_id for v in action.view_ids}
        self.assertEqual(bound["graph"].arch.count('type="line"'), 1)
        self.assertIn('default_group_by="expiry_state"',
                      bound["kanban"].arch)

    def test_days_to_expiry(self):
        """Days to expiry is signed and 0 without an expiry date."""
        self.assertEqual(self._doc(20).days_to_expiry, 20)
        self.assertEqual(self._doc(-3).days_to_expiry, -3)
        no_expiry = self.env["education.document"].create({
            "application_id": self.application.id,
            "document_type_id": self.doc_type.id,
        })
        self.assertEqual(no_expiry.days_to_expiry, 0)

    def test_chart_and_kanban_groupings(self):
        """Documents group by expiry status and by expiry month."""
        self._doc(-10)
        self._doc(10)
        self._doc(200)
        self.env.flush_all()
        Document = self.env["education.document"]
        domain = [("application_id", "=", self.application.id),
                  ("expiry_date", "!=", False)]
        by_status = dict(Document._read_group(
            domain, ["expiry_state"], ["__count"]))
        self.assertEqual(by_status["expired"], 1)
        self.assertEqual(by_status["expiring_soon"], 1)
        self.assertEqual(by_status["valid"], 1)
        # chart: month x status
        rows = Document._read_group(
            domain, ["expiry_date:month", "expiry_state"], ["__count"])
        self.assertEqual(sum(count for *_keys, count in rows), 3)

    def test_daily_refresh_corrects_stale_status(self):
        """The daily cron recomputes an expiry status that went stale."""
        doc = self._doc(5)
        self.assertEqual(doc.expiry_state, "expiring_soon")
        # Simulate a status that went stale as days passed.
        self.env.cr.execute(
            "UPDATE education_document SET expiry_state = 'valid' "
            "WHERE id = %s", (doc.id,))
        doc.invalidate_recordset(["expiry_state"])
        self.assertEqual(doc.expiry_state, "valid")
        self.env["education.document"]._cron_refresh_expiry_state()
        doc.invalidate_recordset(["expiry_state"])
        self.assertEqual(doc.expiry_state, "expiring_soon")
