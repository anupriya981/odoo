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
from datetime import date
from dateutil.relativedelta import relativedelta

from odoo import http, fields, _
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal, \
    pager as portal_pager


class EducationFeePortal(CustomerPortal):
    """Customer portal pages for the fees of the logged-in student."""

    def _get_student_fee_domain(self):
        """Domain for fees across all student/guardian enrollments up to the
        current month."""
        today = date.today()
        end_of_month = today + relativedelta(day=31)

        # Collect partner IDs across all enrollments for current user
        user_partner = request.env.user.partner_id
        enrollments = request.env["education.enrollment"].sudo().search([
            ('student_partner_id', '=', user_partner.id),
        ])

        partner_ids = set()
        for rec in enrollments:
            if getattr(rec, "student_partner_id", None):
                partner_ids.add(rec.student_partner_id.id)
            if getattr(rec, "guardian_partner_id", None):
                partner_ids.add(rec.guardian_partner_id.id)

        # Fallback to current user partner if no specific enrollment
        # partners were found
        if not partner_ids:
            partner_ids.add(user_partner.id)

        return [
            ("move_type", "=", "out_invoice"),
            ("invoice_type", "!=", False),
            ("invoice_date_due", "<=", fields.Date.to_string(end_of_month)),
            ("partner_id", "in", list(partner_ids)),
        ]

    def _prepare_home_portal_values(self, counters):
        """Add the student fee counter to the portal home."""
        values = super()._prepare_home_portal_values(counters)
        if "student_fee_count" in counters:
            domain = self._get_student_fee_domain()
            values["student_fee_count"] = request.env[
                "account.move"].sudo().search_count(domain)
            print(values)
        return values

    @http.route(["/my/fees", "/my/fees/page/<int:page>"], type="http",
                auth="user", website=True)
    def portal_my_fees(
            self,
            page=1,
            date_begin=None,
            date_end=None,
            sortby=None,
            filterby=None,
            search=None,
            search_in="all",
            **_kwargs
    ):
        """List the student's fee invoices with sorting, filters, search and
        paging.
        """
        values = self._prepare_portal_layout_values()
        AccountMove = request.env["account.move"].sudo()
        domain = self._get_student_fee_domain()

        # ── 1. Sorting Options
        # ────────────────────────────────────────────────
        searchbar_sortings = {
            "due_date": {"label": _("Due Date"),
                         "order": "invoice_date_due asc, id desc"},
            "date": {"label": _("Newest"),
                     "order": "invoice_date desc, id desc"},
            "name": {"label": _("Invoice #"), "order": "name desc"},
            "amount": {"label": _("Amount"), "order": "amount_total desc"},
        }
        if not sortby or sortby not in searchbar_sortings:
            sortby = "due_date"
        order = searchbar_sortings[sortby]["order"]

        # ── 2. Filtering Options (Fee Type & Status) ───────────────────────
        searchbar_filters = {
            "all": {"label": _("All Fees"), "domain": []},
            "hostel_fee": {"label": _("Hostel Fee"),
                           "domain": [("invoice_type", "=", "hostel_fee")]},
            "exam_fee": {"label": _("Exam Fee"),
                         "domain": [("invoice_type", "=", "exam_fee")]},
            "general": {"label": _("General Fee"),
                        "domain": [("invoice_type", "=", "general")]},
            "admission_fee": {"label": _("Admission Fee"), "domain": [
                ("invoice_type", "=", "admission_fee")]},
            "transport_fee": {"label": _("Transport Fee"), "domain": [
                ("invoice_type", "=", "transport_fee")]},
            "unpaid": {"label": _("Unpaid / Pending"), "domain": [
                ("payment_state", "in", ("not_paid", "partial"))]},
            "paid": {"label": _("Paid"), "domain": [
                ("payment_state", "in", ("paid", "in_payment"))]},
        }
        if not filterby or filterby not in searchbar_filters:
            filterby = "all"
        domain += searchbar_filters[filterby]["domain"]

        # ── 3. Search Options ──────────────────────────────────────────────
        searchbar_inputs = {
            "all": {"input": "all", "label": _("Search All")},
            "name": {"input": "name", "label": _("Search Invoice #")},
            "student": {"input": "student",
                        "label": _("Search Student / Partner")},
        }

        if search and search_in:
            search_domain = []
            if search_in in ("all", "name"):
                search_domain = ["|", ("name", "ilike",
                                       search)] if search_domain else [
                    ("name", "ilike", search)]
            if search_in in ("all", "student"):
                search_domain = ["|", search_domain,
                                 ("partner_id.name", "ilike",
                                  search)] if search_domain else [
                    ("partner_id.name", "ilike", search)]
            domain += search_domain

        # ── 4. Pagination ──────────────────────────────────────────────────
        fee_count = AccountMove.search_count(domain)
        pager = portal_pager(
            url="/my/fees",
            url_args={
                "date_begin": date_begin,
                "date_end": date_end,
                "sortby": sortby,
                "filterby": filterby,
                "search_in": search_in,
                "search": search,
            },
            total=fee_count,
            page=page,
            step=self._items_per_page,
        )

        # ── 5. Fetch Records ───────────────────────────────────────────────
        invoices = AccountMove.search(
            domain,
            order=order,
            limit=self._items_per_page,
            offset=pager["offset"],
        )

        values.update({
            "invoices": invoices,
            "page_name": "my_fee",
            "pager": pager,
            "default_url": "/my/fees",
            "searchbar_sortings": searchbar_sortings,
            "sortby": sortby,
            "searchbar_filters": searchbar_filters,
            "filterby": filterby,
            "searchbar_inputs": searchbar_inputs,
            "search_in": search_in,
            "search": search,
        })
        return request.render("education_financial_management.portal_my_fees",
                              values)
