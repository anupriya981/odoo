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

import logging

from odoo import api, fields, models, _

_logger = logging.getLogger(__name__)


class EducationDocumentType(models.Model):
    """Extend education.document.type with expiry alert configuration."""

    _inherit = "education.document.type"

    expiry_alert_days = fields.Integer(
        string="Alert Before Expiry (days)",
        default=30,
        help="Send expiry reminder this many days before the expiry date.",
    )


class EducationDocument(models.Model):
    """Extend education.document with expiry state tracking and automated
    alerts."""

    _inherit = "education.document"

    # --- 1. Computed Fields ---
    expiry_state = fields.Selection(
        selection=[
            ("no_expiry", "No Expiry"),
            ("valid", "Valid"),
            ("expiring_soon", "Expiring Soon"),
            ("expired", "Expired"),
        ],
        string="Expiry Status",
        compute="_compute_expiry_state",
        store=True,
        help="Automatically computed from expiry_date and alert threshold.",
    )

    # --- 2. Compute Methods ---
    days_to_expiry = fields.Integer(
        string="Days to Expiry",
        compute="_compute_days_to_expiry",
        help="Days left until the expiry date; negative once expired.",
    )

    @api.depends("expiry_date")
    def _compute_days_to_expiry(self):
        """Days left until the expiry date; 0 when there is no expiry date."""
        today = fields.Date.today()
        for rec in self:
            rec.days_to_expiry = (
                (rec.expiry_date - today).days if rec.expiry_date else 0)

    @api.depends(
        "expiry_date",
        "document_type_id.expiry_alert_days",
        "state",
    )
    def _compute_expiry_state(self):
        """Compute the expiry status of each document.

        A document without an expiry date has no expiry; one whose date is
        past is expired; one expiring within the alert days of its type is
        expiring soon; any other is valid.
        """
        today = fields.Date.today()
        for rec in self:
            if not rec.expiry_date:
                rec.expiry_state = "no_expiry"
                continue
            if rec.expiry_date < today:
                rec.expiry_state = "expired"
            else:
                alert_days = rec.document_type_id.expiry_alert_days or 30
                delta = (rec.expiry_date - today).days
                if delta <= alert_days:
                    rec.expiry_state = "expiring_soon"
                else:
                    rec.expiry_state = "valid"

    # --- 3. Cron & Business Methods ---
    @api.model
    def _cron_send_expiry_alerts(self):
        """Weekly cron job to send document expiry alerts.

        1. Mark verified documents past expiry_date as expired.
        2. Send alert emails for expiring_soon and expired documents.
        """
        today = fields.Date.today()
        template = self.env.ref(
            "education_document_management.mail_template_doc_expiry",
            raise_if_not_found=False,
        )
        docs = self.search([
            ("expiry_date", "!=", False),
            ("state", "=", "verified"),
            ("active", "=", True),
        ])
        alert_sent = 0
        for doc in docs:
            if not doc.expiry_date:
                continue

            alert_days = doc.document_type_id.expiry_alert_days or 30
            delta = (doc.expiry_date - today).days

            is_expired = delta < 0
            is_expiring = 0 <= delta <= alert_days

            if not (is_expired or is_expiring):
                continue

            enr = doc.enrollment_id
            partner = (
                        enr.guardian_partner_id or enr.student_partner_id) \
                if enr else False
            if template and partner and partner.email:
                try:
                    template.send_mail(
                        doc.id,
                        force_send=False,
                        email_values={"email_to": partner.email},
                    )
                    alert_sent += 1
                except Exception as e:
                    _logger.error(
                        "Document expiry alert failed for doc %s (partner "
                        "%s): %s",
                        doc.id, partner.id, e,
                    )

        return _("Document expiry alerts queued: %d") % alert_sent

    @api.model
    def _cron_refresh_expiry_state(self):
        """Daily cron: keep the stored expiry status current.

        ``expiry_state`` depends on today's date, which the ORM cannot track,
        so without this a document would stay "Valid" after it starts
        expiring. The Expiry Report (chart, kanban, pivot) groups on it.
        """
        docs = self.search([("expiry_date", "!=", False)])
        self.env.add_to_compute(self._fields["expiry_state"], docs)
        docs.flush_recordset(["expiry_state"])
        return _("Expiry status refreshed for %d documents.") % len(docs)
