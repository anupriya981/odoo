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
"""Student-facing hostel accommodation portal."""

from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal


class HostelPortal(CustomerPortal):
    """Expose only the logged-in student's own hostel allocations."""

    def _prepare_home_portal_values(self, counters):
        """Add the hostel allocation counter to the portal home.

        It is computed only when ``hostel_allocation_count`` is requested and
        counts the allocations of the logged-in student.
        """
        values = super()._prepare_home_portal_values(counters)
        if "hostel_allocation_count" in counters:
            partner = request.env.user.partner_id
            enrollments = request.env["education.enrollment"].sudo().search([
                ("student_partner_id", "=", partner.id),
            ], limit=1)
            allocations = request.env[
                'education.hostel.allocation'].sudo().search([
                ('enrollment_id', 'in', enrollments.id),
                ('state', '=', 'confirmed'),
            ])
            values["hostel_allocation_count"] = len(allocations)
        return values

    def _get_own_allocations(self):
        """Return allocations owned by the current portal user's enrollment.

        The domain performs the primary server-side restriction.  Keep the
        explicit ownership filter as a second guard before records are handed
        to the template, following the other student portal controllers.
        """
        partner = request.env.user.partner_id
        allocations = request.env[
            "education.hostel.allocation"].sudo().search(
            [("enrollment_id.student_partner_id", "=", partner.id)],
            order="date_from desc, id desc",
        )
        return allocations.filtered(
            lambda a: a.enrollment_id.student_partner_id == partner
        )

    @http.route(["/my/hostel"], type="http", auth="user", website=True)
    def portal_my_hostel(self, **_kwargs):
        """Render the current/pending accommodation and vacated history."""
        allocations = self._get_own_allocations()
        current_allocation = allocations.filtered(
            lambda allocation: allocation.state == "confirmed"
        )[:1]
        pending_allocation = allocations.filtered(
            lambda allocation: allocation.state == "draft"
        )[:1]

        return request.render(
            "education_hostel.portal_my_hostel",
            {
                "current_allocation": current_allocation,
                "pending_allocation": pending_allocation,
                'page_name': 'My Hostel'
            },
        )

    @http.route(["/my/hostel/payment"], type="http", auth="user",
                website=True)
    def hostel_fee_payment(self, **_kwargs):
        """List the posted hostel invoices of the logged-in user."""
        partner = request.env.user.partner_id
        invoices = request.env['account.move'].sudo().search([
            ('partner_id', '=', partner.id),
            ('move_type', '=', 'out_invoice'),
            ('state', '=', 'posted'),
            ('allocation_id', '!=', False),
        ], order='invoice_date desc, id desc')

        return request.render('education_hostel.hostel_payment', {
            'invoices': invoices,
            'page_name': 'Hostel Invoices'
        })
