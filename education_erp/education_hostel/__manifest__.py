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
    "name": "Education ERP — Hostel",
    "version": "19.0.1.0.0",
    "category": "Education",
    "summary": "Hostel properties, room management, student allocation and "
               "occupancy",
    "description": """
Education ERP — Hostel
======================

Hostel properties, room management, student allocation and occupancy.

Part of the Educational ERP — LMS System built on Odoo 19 Community Edition
by Cybrosys Techno Solutions.

Version: 19.0.1.0.0  |  License: OPL-1
    """,
    "author": "Cybrosys Techno Solutions",
    "maintainer": "Cybrosys Techno Solutions",
    "company": "Cybrosys Techno Solutions",
    "website": "https://www.cybrosys.com",
    "license": "OPL-1",
    "depends": ["education_core", "education_security",
                "education_notification", "education_financial_management",
                "mail", "account"],
    "data": [
        "data/ir_cron_data.xml",
        "data/hostel_fee_templates.xml",
        "security/ir.model.access.csv",
        "security/record_rules.xml",
        "views/education_hostel_allocation_views.xml",
        "views/education_hostel_room_views.xml",
        "views/eduation_hostel_property_views.xml",
        "views/account_move_views.xml",
        "views/portal_templates.xml",
        "views/hostel_dashboard_views.xml",
        "views/menus.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "education_hostel/static/src/dashboard/**/*",
        ],
    },
    "demo": [
        "demo/education_hostel_demo.xml",
    ],
    "installable": True,
    "application": True,
    "auto_install": False,
    "sequence": 18,
}
