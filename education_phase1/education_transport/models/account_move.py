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
"""Account Move Extension for Education Transport.

Extends customer invoices with transportation fee invoice type
and links invoices to student transport assignments.
"""

from odoo import fields, models


class AccountMove(models.Model):
    """Extend account.move with transport assignment and fee tracking."""

    _inherit = "account.move"
    _description = "Account Move"

    # ── 1. Selection Fields
    # ───────────────────────────────────────────────────
    invoice_type = fields.Selection(
        selection_add=[("transportation_fee", "Transportation Fee")],
        ondelete={"transportation_fee": "set default"},
        help="Type of educational invoice or fee category.",
    )

    # ── 2. Relational Fields
    # ──────────────────────────────────────────────────
    assignment_id = fields.Many2one(
        comodel_name="education.transport.assignment",
        string="Transport Assignment",
        index=True,
        ondelete="set null",
        help="Linked student transport assignment.",
    )
