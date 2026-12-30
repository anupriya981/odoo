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
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ScholarshipApplicationReject(models.TransientModel):
    """Wizard that asks for a reason before rejecting an application."""

    _name = "scholarship.application.reject"
    _description = "Reject Scholarship Application Wizard"

    application_id = fields.Many2one(
        comodel_name="education.scholarship.application",
        string="Scholarship Application",
        required=True,
        readonly=True,
        help="Scholarship application to be rejected.",
    )
    rejection_reason = fields.Text(
        string="Rejection Reason",
        required=True,
        help="Provide the reason for rejecting this scholarship application.",
    )

    @api.constrains("rejection_reason")
    def _check_rejection_reason(self):
        """The rejection reason cannot be empty."""
        for rec in self:
            if not rec.rejection_reason or not rec.rejection_reason.strip():
                raise ValidationError(
                    _("Please provide a valid rejection reason."))

    def action_confirm_reject(self):
        """Confirm rejection, set state to rejected, and log in chatter."""
        self.ensure_one()
        reason = (self.rejection_reason or "").strip()

        self.application_id.write({
            "state": "rejected",
            "rejection_reason": reason,
        })

        # Post note into chatter
        body = _("Application rejected by %s.<br/><b>Reason:</b> %s") % (
            self.env.user.name,
            reason,
        )
        self.application_id.message_post(body=body)

        return {"type": "ir.actions.act_window_close"}