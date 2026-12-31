# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
import json
from io import BytesIO
import base64
from openpyxl import load_workbook
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
import logging

_logger = logging.getLogger(__name__)


class SpreadsheetDashboardGroup(models.Model):
    _inherit = 'spreadsheet.dashboard.group'

    # Add these fields to store temporary email data
    # email_to = fields.Char(string="Email To", help="Recipients email addresses")
    # share_url = fields.Char(string="Share URL", help="Temporary share URL for email")

    @api.model
    def _send_monthly_spreadsheet_reports(self):
        dashboards = self.search([])

        # Static recipient list
        recipients = [
            'kaylb@acquipt.com',
            'jeffl@langere.com',
            'clintl@redguard.com',
            'timt@redguard.com',
            'derrickn@thelangecompanies.com',
        ]

        template = self.env.ref('auto_distribute_acquipt_dashboard.monthly_spreadsheet_template')

        for dashboard in dashboards:
            if dashboard.name != 'Executive Summary':
                continue

            if not dashboard.dashboard_ids:
                continue

            for line in dashboard.dashboard_ids:
                if line.name != 'Acquipt Executive Summary':
                    continue
                if not line.is_published:
                    continue
                if not line.share_url:
                    share = self.env['spreadsheet.dashboard.share'].search(
                        [('dashboard_id', '=', line.id)],
                        order='create_date desc',
                        limit=1
                    )
                    line.dashboard_share_id = share.id
                    line.share_url = share.full_url if share else False
                # Prepare email values
                mail_values = {
                    'subject': f'Monthly {dashboard.name}',
                    'body_html': f"""
                          <p>Dear Team,</p>
                            <p>Please visit the automatically generated URL for the monthly executive summary:</p>
                            <p>
                                <a href="{line.share_url}" style="color: #3399FF;" target="_blank">
                                    {line.share_url}
                                </a>
                            </p>
                            <p>You may download it if you need to keep a copy.</p>
                      """,
                    # 'attachment_ids': [(4, attachment.id)],
                    'email_to': ','.join(recipients),
                    'auto_delete': True,
                }
                mail = self.env['mail.mail'].create(mail_values)
                mail.send()

class SpreadsheetDashboard(models.Model):
    _inherit = 'spreadsheet.dashboard'

    dashboard_share_id = fields.Many2one('spreadsheet.dashboard.share')
    share_url = fields.Char(string="Share URL")
    share_url_demo = fields.Char(string="Share URL", compute='_compute_dashboard_share_url_demo')

    def _compute_dashboard_share_url_demo(self):
        self.share_url_demo = False
        for dashboard in self:
            share = self.env['spreadsheet.dashboard.share'].search(
                [('dashboard_id', '=', dashboard.id)],
                order='create_date desc',
                limit=1
            )
            dashboard.dashboard_share_id = share.id
            dashboard.share_url = share.full_url if share else False
