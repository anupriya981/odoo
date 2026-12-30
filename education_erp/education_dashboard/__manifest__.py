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
    "name": "Education ERP — Dashboard",
    "version": "19.0.1.0.0",
    "category": "Education",
    "sequence": 25,
    "summary": "Admin and Faculty OWL dashboards with live KPIs and quick "
               "actions",
    "description": """
Education ERP — Dashboard
=========================

Role-specific OWL dashboards with live KPIs and quick actions for
administrators and faculty members.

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
        "education_config",
        "education_security",
    ],
    "data": [
        "views/dashboard_actions.xml",
        "views/dashboard_menus.xml",
    ],
    "demo": [],
    "assets": {
        "web.assets_backend": [
            "education_dashboard/static/src/scss/dashboard.scss",
            "education_dashboard/static/src/scss/dashboard_filters.scss",
            "education_dashboard/static/src/js/admin_dashboard.js",
            "education_dashboard/static/src/js/faculty_dashboard.js",
            "education_dashboard/static/src/xml/admin_dashboard.xml",
            "education_dashboard/static/src/xml/faculty_dashboard.xml",
        ],
    },
    "installable": True,
    "auto_install": True,
    "application": False,
}
