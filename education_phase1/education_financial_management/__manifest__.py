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
    "name": "Education ERP — Financial Management",
    "version": "19.0.1.0.0",
    "category": "Education",
    "summary": "Fee structures, invoices, payments, overdue reminders and "
               "fee reports",
    "description": """
Education ERP — Financial Management
====================================

* Fee plan master with components (tuition, lab, transport, etc.)
* Auto-invoice generation from enrollment fee plan
* Scholarship / concession deduction on invoice
* Daily overdue reminder cron + email notification
* Fee Receipt PDF report (QWeb)
* Outstanding Fees pivot & graph dashboard
* Finance Dashboard (OWL) with period / year / class / fee-type filters
* Reporting: fee invoice ageing, fee components, payments, instalments
* Student Fee Statement PDF
* Enrolled-invoice shortcut in Fees menu

Part of the Educational ERP — LMS System built on Odoo 19 Community Edition
by Cybrosys Techno Solutions.

Version: 19.0.5.0.0  |  License: OPL-1
    """,
    "author": "Cybrosys Techno Solutions",
    "company": "Cybrosys Techno Solutions",
    "maintainer": "Cybrosys Techno Solutions",
    "website": "https://www.cybrosys.com",
    "license": "OPL-1",
    "depends": [
        "education_core",
        "account",
        "mail",
        "education_exam",
    ],
    "data": [
        "security/ir.model.access.csv",
        "security/record_rules.xml",

        "data/mail_template_fee_overdue.xml",
        "data/fee_component_type_data.xml",
        "data/ir_cron.xml",
        "views/education_fee_plan_views.xml",
        "views/education_fee_component_views.xml",
        "views/education_enrollment_views.xml",
        "views/education_analytics_views.xml",
        "views/account_move_views.xml",
        "views/portal_templates.xml",
        "views/education_finance_report_views.xml",
        "views/finance_dashboard_views.xml",
        "views/menus.xml",
        "report/fee_receipt_report.xml",
        "report/fee_statement_report.xml",
    ],
    "assets": {
        "web.assets_backend": [
            # Finance Dashboard — self-contained (own styles, base class and
            "education_financial_management/static/src/dashboard/"
            "finance_dashboard.scss",
            "education_financial_management/static/src/dashboard/"
            "finance_common.js",
            "education_financial_management/static/src/dashboard/"
            "finance_components.js",
            "education_financial_management/static/src/dashboard/"
            "finance_components.xml",
            "education_financial_management/static/src/dashboard/"
            "finance_dashboard.js",
            "education_financial_management/static/src/dashboard/"
            "finance_dashboard.xml",
        ],
    },
    "demo": [
        "demo/education_financial_management_demo.xml",
    ],
    "installable": True,
    "application": True,
    "auto_install": True,
    "sequence": 2,
}
