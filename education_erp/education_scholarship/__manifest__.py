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
    "name": "Education ERP — Scholarships",
    "version": "19.0.1.0.0",
    "category": "Education",
    "summary": "Scholarship applications, review workflow and fee allocation",
    "description": """
Education ERP — Scholarships
============================

Scholarship applications, review workflow and fee allocation.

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
        "education_financial_management",
        "education_exam",
        "portal",
    ],
    "data": [
        # Security
        "security/ir.model.access.csv",
        "security/record_rules.xml",
        # Data
        "data/ir_sequence_data.xml",
        "data/scholarship_product_data.xml",
        # Views
        "data/scholarship_cron.xml",
        "views/education_scholarship_criteria_views.xml",
        "views/education_scholarship_eligibility_criteria_view.xml",
        "views/education_scholarship_views.xml",
        "views/education_scholarship_application_views.xml",
        "views/account_move_views.xml",
        "views/education_scholarship_report_views.xml",
        # Reports (PDF / QWeb)
        "report/scholarship_summary_report.xml",
        # Wizards
        "wizard/scholarship_application_reject_views.xml",
        # Menus
        "views/scholarship_menus.xml",
        # Portal / Website Templates
        "views/portal_templates.xml",
    ],
    "demo": [
        "demo/education_scholarship_demo.xml",
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
    "sequence": 17,
}
