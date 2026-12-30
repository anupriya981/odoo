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
"""Hostel allocation invoice extension."""

from odoo import api, fields, models, _
from odoo.exceptions import UserError


class AccountMove(models.Model):
    """Extends account.move to link invoices with hostel room allocations."""

    _inherit = "account.move"

    # ── 1. Basic Fields ───────────────────────────────────────────────────
    invoice_type = fields.Selection(
        selection_add=[("hostel_fee", "Hostel Fee")],
        help="Type of educational invoice or fee category.",
    )

    # ── 2. Relational Fields ──────────────────────────────────────────────
    allocation_id = fields.Many2one(
        comodel_name="education.hostel.allocation",
        string="Allocation",
        index=True,
        ondelete="set null",
        help="Hostel room allocation linked to this fee invoice.",
    )

    # ── 3. Related Fields ─────────────────────────────────────────────────
    allocation_state = fields.Selection(
        related="allocation_id.state",
        string="Allocation State",
        store=True,
        readonly=True,
        index=True,
        help="Current state of the associated hostel allocation.",
    )
    room_id = fields.Many2one(
        comodel_name="education.hostel.room",
        related="allocation_id.room_id",
        string="Room",
        store=True,
        readonly=True,
        help="Hostel room associated with this fee invoice.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        """Create invoices; a hostel warden may only create hostel fee
        invoices.
        """
        if self.env.user.has_group(
                "education_core.group_education_hostel_warden"):
            for val in vals_list:
                if val.get('invoice_type') != "hostel_fee":
                    raise UserError(
                        _("Warden can only create hostel fee invoices."))

        return super().create(vals_list)
