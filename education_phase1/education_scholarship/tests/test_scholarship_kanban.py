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
"""Tests — scholarship kanban board."""

from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestScholarshipKanban(TransactionCase):
    """Tests of the scholarship kanban board."""

    def test_action_opens_on_the_kanban(self):
        """The scholarship action opens on the kanban view first."""
        action = self.env.ref(
            "education_scholarship.action_education_scholarship")
        self.assertEqual(action.view_mode.split(",")[:3],
                         ["kanban", "list", "form"])

    def test_kanban_is_grouped_by_state_and_coloured_by_type(self):
        """The kanban is grouped by state, coloured by type, not draggable."""
        arch = self.env["education.scholarship"].get_view(
            view_type="kanban")["arch"]
        self.assertIn('default_group_by="state"', arch)
        self.assertIn('records_draggable="false"', arch)
        for scholarship_type in ("merit", "need", "sports", "other"):
            self.assertIn(scholarship_type, arch)
