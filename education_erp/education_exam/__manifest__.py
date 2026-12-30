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
{
    "name": "Education ERP — Examinations",
    "version": "19.0.1.0.0",
    "category": "Education",
    "summary": "Exam scheduling, hall seating, results, mark sheets and "
               "re-evaluation",
    "description": """
Education ERP — Examinations
============================

Sprint 4 (S4-T01 – S4-T11):
  - education.exam: Exam scheduling, state machine (
  draft→scheduled→ongoing→published→closed)
  - education.exam.paper: Subject schedule lines with date, time, hall, marks
  - education.exam.seating: Auto-assign hall + seat from enrolled students (
  S4-T02)
  - education.exam.invigilator: Faculty assigned to halls per exam date (
  S4-T03)
  - education.exam.result: Mark entry with percentage, grade (A+–F), 
  pass/fail, rank (S4-T04,T05)
  - education.exam.result.history: Full audit log of every marks change (
  S4-T06)
  - Re-evaluation wizard: Request re-check, resets result to draft (S4-T06)
  - Admit Card QWeb PDF: Student name, roll no, schedule, hall, seat, 
  rules (S4-T08)
  - Bulk Mark Entry wizard: Enter all students" marks for one subject at 
  once (S4-T09)
  - Mark Sheet / Progress Card QWeb PDF: All subjects, marks, grades, 
  rank (S4-T10)
  - Unit tests covering all the above (S4-T11)

Part of the Educational ERP — LMS System built on Odoo 19 Community Edition
by Cybrosys Techno Solutions.

Version: 19.0.1.0.0  |  License: OPL-1
    """,
    "author": "Cybrosys Techno Solutions",
    "maintainer": "Cybrosys Techno Solutions",
    "company": "Cybrosys Techno Solutions",
    "website": "https://www.cybrosys.com",
    "license": "OPL-1",
    "depends": [
        "education_core",
        "education_analytics",
    ],
    "data": [
        # ── 1. Security & Access Control ──────────────────────────────────
        "security/ir.model.access.csv",
        "security/record_rules.xml",

        # ── 2. Master Data & Sequences ────────────────────────────────────
        "data/ir_sequence.xml",
        "data/grade_system_data.xml",

        # ── 3. Wizards ────────────────────────────────────────────────────
        # Loaded before views because education_exam_result_views.xml
        # references
        # education_exam_reevaluation_action defined in
        # education_exam_reevaluation_views.xml
        "wizard/education_exam_mark_entry_views.xml",
        "wizard/education_exam_reevaluation_reject_views.xml",
        "wizard/education_exam_reevaluation_views.xml",
        "wizard/education_exam_result_revaluate_views.xml",
        "wizard/education_exam_result_print_views.xml",

        # ── 4. Backend Views ──────────────────────────────────────────────
        # Base configuration and independent views first
        "views/education_exam_grade_system_views.xml",
        "views/education_exam_seating_views.xml",
        "views/education_exam_reevaluation_request_views.xml",
        "views/account_move_views.xml",
        "views/analytics_views.xml",
        "views/education_exam_result_views.xml",
        "views/education_exam_views.xml",
        "views/education_exam_report_views.xml",
        # ── 5. Web Portal Templates ───────────────────────────────────────
        "views/portal_templates.xml",
        # ── 6. Reports (PDF / QWeb) ───────────────────────────────────────
        "report/admit_card_report.xml",
        "report/mark_sheet_report.xml",
        "report/individual_result_report.xml",
        "report/exam_results_report.xml",
        "report/exam_analysis_report.xml",
        # ── 7. Menus (Always last — references all actions defined above) ──
        "views/menus.xml",
    ],
    "demo": [
        "demo/education_exam_demo.xml",
    ],
    "installable": True,
    "application": True,
    "auto_install": False,
    "sequence": 11,
}
