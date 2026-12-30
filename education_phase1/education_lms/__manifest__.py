# -*- coding: utf-8 -*-
###############################################################################
#
#    Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2026-TODAY Cybrosys Technologies(<https://www.cybrosys.com>).
#    Author: Cybrosys Techno Solutions(<https://www.cybrosys.com>)
#
#    This program is under the terms of the Odoo Proprietary License v1.0 (OPL-1)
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
    "name": "Education ERP — LMS",
    "version": "19.0.1.0.0",
    "category": "Education",
    "summary": "Courses, lessons, quiz engine, completion tracking and certificates",
    "description": """
        Education ERP — LMS
        ===================
        
        Courses, lessons, quiz engine, completion tracking and certificates.
        
        Part of the Educational ERP — LMS System built on Odoo 19 Community Edition
        by Cybrosys Techno Solutions.
        
        Version: 19.0.1.0.0  |  License: LGPL-3
    """,
    "author": "Cybrosys Techno Solutions",
    "website": "https://www.cybrosys.com",
    "license": "LGPL-3",
    "depends": ["education_core", "mail", "portal","website"],
    "data": [
        "security/ir.model.access.csv",
        "security/record_rules.xml",
        "views/lms_views.xml",
        "views/ims_course_view.xml",
        "views/lms_lesson_view.xml",
        "views/lms_quiz_view.xml",
        "views/lms_enrollment.xml",
        "views/portal_lms_templates.xml",
        "views/portal_lms_quiz_templates.xml",
        "report/certificate_report.xml",
        "views/menus.xml",
    ],
    "demo": [],
    "installable": True,
    "application": True,
    "auto_install": False,
    "sequence": 13,
}
