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
"""Tests — hostel allocation kanban board."""

from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestHostelAllocationKanban(TransactionCase):
    """Tests of the hostel allocation kanban board."""

    def test_action_opens_on_the_kanban(self):
        """The allocations action opens on the kanban view first."""
        action = self.env.ref(
            "education_hostel.action_education_hostel_allocation")
        self.assertEqual(action.view_mode.split(",")[:3],
                         ["kanban", "list", "form"])

    def test_kanban_is_grouped_by_state(self):
        """The kanban is grouped by state and cards are not draggable."""
        arch = self.env["education.hostel.allocation"].get_view(
            view_type="kanban")["arch"]
        self.assertIn('default_group_by="state"', arch)
        self.assertIn('records_draggable="false"', arch)
        self.assertIn("fee_due", arch)
