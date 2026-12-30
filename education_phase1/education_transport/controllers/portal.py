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

from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal


class TransportPortal(CustomerPortal):
    """Shows students their own transportation details."""

    def _prepare_home_portal_values(self, counters):
        """Add the transport assignment counter to the portal home.

        It is computed only when the counter is requested, for the logged-in
        student.
        """
        values = super()._prepare_home_portal_values(counters)
        partner = request.env.user.partner_id
        enrollment = request.env[
            "education.enrollment"
        ].sudo().search([
            ("student_partner_id", "=", partner.id),
        ], limit=1)
        transportation_count = 0
        if enrollment:
            transportation_count = request.env[
                "education.transport.assignment"
            ].sudo().search_count([
                ("enrollment_id", "=", enrollment.id),
            ])
        if "transportation_count" in counters:
            values["transportation_count"] = transportation_count
        return values

    def _get_own_assignments(self):
        """Return transport assignments owned by the current portal user's
        enrollment.

        The domain performs the primary server-side restriction.  Keep the
        explicit ownership filter as a second guard before records are handed
        to the template, following the other student portal controllers
        (see HostelPortal._get_own_allocations).
        """
        partner = request.env.user.partner_id
        assignments = request.env[
            "education.transport.assignment"].sudo().search(
            [("enrollment_id.student_partner_id", "=", partner.id)],
            order="academic_year_id desc, id desc",
        )
        return assignments.filtered(
            lambda assignment:
            assignment.enrollment_id.student_partner_id == partner
        )

    @http.route(["/my/transportation"], type="http", auth="user",
                website=True)
    def transportation_home(self, **_kwargs):
        """Render the current transport assignment and past assignment
        history."""
        assignments = self._get_own_assignments()
        current_assignment = assignments.filtered(
            lambda assignment: assignment.state == "active"
        )[:1]
        assignment_history = assignments.filtered(
            lambda assignment: assignment.state == "inactive"
        )

        return request.render(
            "education_transport.portal_my_transportation",
            {
                "current_assignment": current_assignment,
                "assignment_history": assignment_history,
                "page_name": "My Transportation",
            },
        )

    @http.route(["/my/transportation/payment"], type="http", auth="user",
                website=True)
    def transportation_fee_payment(self, **_kwargs):
        """List posted transportation invoices the student can pay online."""
        partner = request.env.user.partner_id
        invoices = request.env["account.move"].sudo().search([
            ("partner_id", "=", partner.id),
            ("move_type", "=", "out_invoice"),
            ("state", "=", "posted"),
            ("assignment_id", "!=", False),
        ], order="invoice_date desc, id desc")

        return request.render(
            "education_transport.portal_transportation_payment",
            {
                "invoices": invoices,
                "page_name": "Transportation Invoices",
            },
        )
