# -- coding: utf-8 --
#############################################################################
#
#    Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2026-TODAY Cybrosys Technologies(<https://www.cybrosys.com>)
#    Author: Cybrosys Techno Solutions(<https://www.cybrosys.com>)
#
#    You can modify it under the terms of the GNU AFFERO
#    GENERAL PUBLIC LICENSE (AGPL v3), Version 3.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU AFFERO GENERAL PUBLIC LICENSE (AGPL v3) for more details.
#
#    You should have received a copy of the GNU AFFERO GENERAL PUBLIC LICENSE
#    (AGPL v3) along with this program.
#    If not, see <http://www.gnu.org/licenses/>.
#
#############################################################################
{
    'name': 'Crowe Timesheet',
    'version': '16.0.1.0.0',
    'category': 'Human Resources/Timesheets',
    'summary': 'Auto-posts unchargeable/waste hours for daily shortfall against required working hours',
    'description': """
       Extends Odoo timesheets for Crowe audit workflow:
        - Detects daily shortfalls between logged hours and required hours
        - Automatically posts balancing entries to an "Unchargeable" project/task
        - Uses the employee's resource calendar for required hours and working days
    """,
    'author': 'Cybrosys Techno Solutions',
    'company': 'Cybrosys Techno Solutions',
    'maintainer': 'Cybrosys Techno Solutions',
    'website': 'https://www.cybrosys.com',
    'depends': [
        'hr_timesheet', 'hr',
        'project', 'crowe_erp',
    ],
    'data': [
        'security/ir.model.access.csv',
        'data/project_data.xml',
        'data/cron_data.xml',
        'wizard/timesheet_report_wizard_view.xml',
        'wizard/admin_exception_wizard_view.xml',
        'wizard/project_profitability_report_wizard_view.xml',
        'wizard/staff_utilization_report_wizard_view.xml',
        'report/report_actions.xml',
        'report/report_timesheet_templates.xml',
        'report/report_admin_exception_templates.xml',
        'report/report_project_profitability_templates.xml',
        'report/report_staff_utilization_templates.xml',
        'report/profitability_report_actions.xml',
        'report/report_profitability_pdf_templates.xml',
        'wizard/project_profitability_report_wizard_inherit.xml',
        'views/timesheet_views.xml',
        'views/hr_leave_type_views.xml',
        'views/resource_calendar_views.xml',
    ],
    'license': 'AGPL-3',
    'installable': True,
    'auto_install': False,
    'application': False,
}
