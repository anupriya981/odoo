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
    "name": "Education ERP — Discipline",
    "version": "19.0.1.0.0",
    "category": "Education",
    "summary": "Disciplinary incidents, inspection logs and action tracking",
    "description": """
Education ERP — Discipline
==========================

Disciplinary incidents, inspection logs and action tracking.

Part of the Educational ERP — LMS System built on Odoo 19 Community Edition
by Cybrosys Techno Solutions.

Version: 19.0.1.0.0  |  License: OPL-1
    """,
    "author": "Cybrosys Techno Solutions",
    "maintainer": "Cybrosys Techno Solutions",
    "company": "Cybrosys Techno Solutions",
    "website": "https://www.cybrosys.com",
    "license": "OPL-1",
    "depends": ['education_core', 'portal'],
    "data": [
        "security/record_rules.xml",
        "security/ir.model.access.csv",
        "data/ir_sequence_data.xml",
        "data/education_discipline_data.xml",
        "views/portal_templates.xml",
        "views/education_violation_type_views.xml",
        "views/education_disciplinary_action_views.xml",
        "views/education_school_rule_views.xml",
        "views/education_discipline_case_views.xml",
        "views/education_enrollment_views.xml",
        "views/discipline_menus.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "education_discipline/static/src/scss/discipline_kanban.scss",
        ],
    },
    "demo": [
        "demo/education_discipline_demo.xml",
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
    "sequence": 14,
}
