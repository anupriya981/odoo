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
"""Tests — exam kanban board and field help texts."""

import ast
import glob
import os

from odoo.modules import get_module_path
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestExamKanbanAndHelp(TransactionCase):
    """Tests of the exam kanban board and of the field help texts."""

    def test_exam_schedule_action_has_kanban_grouped_by_state(self):
        """The exam schedule opens on a kanban grouped by state."""
        action = self.env.ref("education_exam.education_exam_action")
        self.assertEqual(action.view_mode.split(",")[0], "kanban")
        arch = self.env["education.exam"].get_view(view_type="kanban")["arch"]
        self.assertIn('default_group_by="state"', arch)
        # the name is coloured by exam type
        for exam_type in ("unit_test", "mid_term", "final"):
            self.assertIn(exam_type, arch)

    def test_kanban_cards_are_not_draggable(self):
        """Status changes through the workflow buttons, not by dragging."""
        arch = self.env["education.exam"].get_view(view_type="kanban")["arch"]
        self.assertIn('records_draggable="false"', arch)

    def test_every_field_of_the_module_has_help(self):
        """Every field declared in the module's models and wizards must
        carry a help text (shown as a tooltip in the UI)."""
        root = get_module_path("education_exam")
        missing = []
        for folder in ("models", "wizard"):
            for path in glob.glob(os.path.join(root, folder, "*.py")):
                if path.endswith("__init__.py"):
                    continue
                with open(path, encoding="utf-8") as handle:
                    tree = ast.parse(handle.read())
                classes = [
                    n for n in tree.body if isinstance(n, ast.ClassDef)
                ]
                for cls in classes:
                    for node in cls.body:
                        call = getattr(node, "value", None)
                        if not (isinstance(node, ast.Assign)
                                and isinstance(call, ast.Call)
                                and isinstance(call.func, ast.Attribute)
                                and isinstance(call.func.value, ast.Name)
                                and call.func.value.id == "fields"):
                            continue
                        if not any(k.arg == "help" for k in call.keywords):
                            missing.append(
                                f"{os.path.basename(path)}: "
                                f"{cls.name}.{node.targets[0].id}")
        self.assertFalse(missing, "Fields without help: %s" % missing)
