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
"""Data provider for the Hostel Dashboard client action."""

from dateutil.relativedelta import relativedelta

from odoo import api, fields, models


class EducationHostelDashboard(models.AbstractModel):
    """Aggregates occupancy, allocation and fee figures for the dashboard.

    Everything is read with the current user's rights (no sudo), so record
    rules (multi-company, warden restrictions) are respected automatically.
    """

    _name = "education.hostel.dashboard"
    _description = "Hostel Dashboard"

    @api.model
    def get_dashboard_data(self, property_id=False):
        """Return every figure shown on the dashboard.

        :param int property_id: optional hostel property to filter on.
        :rtype: dict
        """
        property_id = int(property_id) if property_id else False
        today = fields.Date.context_today(self)
        month_start = today.replace(day=1)

        properties = self.env["education.hostel.property"].search_read(
            [], ["name", "block", "warden_id"], order="name")

        room_domain = []
        alloc_domain = []
        invoice_domain = [
            ("invoice_type", "=", "hostel_fee"),
            ("move_type", "=", "out_invoice"),
            ("state", "=", "posted"),
        ]
        if property_id:
            room_domain.append(("property_id", "=", property_id))
            alloc_domain.append(("property_id", "=", property_id))
            invoice_domain.append(("room_id.property_id", "=", property_id))

        return {
            "properties": [{"id": p["id"], "name": p["name"]}
                           for p in properties],
            "currency": self._get_currency(),
            "rooms": self._get_room_data(room_domain, properties),
            "allocations": self._get_allocation_data(alloc_domain, today),
            "fees": self._get_fee_data(invoice_domain, today, month_start),
            "list_view_id": self._get_invoice_list_view_id(),
        }

    # ── Helpers ───────────────────────────────────────────────────────────
    @api.model
    def _get_currency(self):
        """Currency symbol, position and decimals of the company."""
        currency = self.env.company.currency_id
        return {
            "symbol": currency.symbol,
            "position": currency.position,
            "decimals": currency.decimal_places,
        }

    @api.model
    def _get_invoice_list_view_id(self):
        """Id of the fee invoice list view, or False when it is missing."""
        view = self.env.ref("education_core.education_fee_invoice_status",
                            raise_if_not_found=False)
        return view.id if view else False

    @api.model
    def _get_room_data(self, room_domain, properties):
        """Room, bed and occupancy figures and the room tiles per property."""
        rooms = self.env["education.hostel.room"].search_read(
            room_domain,
            ["property_id", "room_no", "room_type_id", "capacity",
             "occupied_beds", "available_beds", "state"])
        state_count = {"available": 0, "partially_occupied": 0,
                       "occupied": 0, "maintenance": 0}
        total_beds = occupied_beds = available_beds = maintenance_beds = 0
        per_property = {}
        for room in rooms:
            state_count[room["state"]] += 1
            total_beds += room["capacity"]
            row = per_property.setdefault(room["property_id"][0], {
                "rooms": 0, "beds": 0, "occupied": 0, "available": 0,
                "maintenance": 0, "tiles": [],
            })
            row["tiles"].append({
                "id": room["id"],
                "room_no": room["room_no"] or "",
                "type": room["room_type_id"][1] if room["room_type_id"]
                else "",
                "capacity": room["capacity"],
                "occupied": room["occupied_beds"],
                "state": room["state"],
            })
            row["rooms"] += 1
            row["beds"] += room["capacity"]
            if room["state"] == "maintenance":
                maintenance_beds += room["capacity"]
                row["maintenance"] += 1
                continue
            occupied_beds += room["occupied_beds"]
            available_beds += room["available_beds"]
            row["occupied"] += room["occupied_beds"]
            row["available"] += room["available_beds"]

        usable = total_beds - maintenance_beds
        property_rows = []
        for prop in properties:
            row = per_property.get(prop["id"])
            if not row:
                if room_domain:  # filtered on another property
                    continue
                row = {"rooms": 0, "beds": 0, "occupied": 0, "available": 0,
                       "maintenance": 0, "tiles": []}
            usable_beds = row["beds"] - sum(
                r["capacity"] for r in rooms
                if r["property_id"][0] == prop["id"]
                and r["state"] == "maintenance")
            property_rows.append({
                "id": prop["id"],
                "name": prop["name"],
                "block": prop["block"] or "",
                "warden": prop["warden_id"][1] if prop["warden_id"] else "",
                "rooms": row["rooms"],
                "beds": row["beds"],
                "usable_beds": usable_beds,
                "occupied": row["occupied"],
                "available": row["available"],
                "maintenance": row["maintenance"],
                "tiles": row["tiles"],
                "occupancy": round(
                    row["occupied"] * 100.0 / usable_beds, 1
                ) if usable_beds else 0.0,
            })
        return {
            "total_rooms": len(rooms),
            "state_count": state_count,
            "total_beds": total_beds,
            "occupied_beds": occupied_beds,
            "available_beds": available_beds,
            "maintenance_beds": maintenance_beds,
            "occupancy": round(occupied_beds * 100.0 / usable, 1)
            if usable else 0.0,
            "properties": property_rows,
        }

    @api.model
    def _get_allocation_data(self, alloc_domain, today):
        """Allocation counts plus the recent and the ending-soon allocations.
        """
        Allocation = self.env["education.hostel.allocation"]
        soon = today + relativedelta(days=30)
        recent = Allocation.search_read(
            alloc_domain,
            ["code", "enrollment_id", "room_id", "property_id", "date_from",
             "state", "fee_due"],
            limit=8, order="id desc")
        ending = Allocation.search_read(
            alloc_domain + [("state", "=", "confirmed"),
                            ("date_to", ">=", today),
                            ("date_to", "<=", soon)],
            ["code", "enrollment_id", "room_id", "date_to"],
            limit=6, order="date_to")
        return {
            "confirmed": Allocation.search_count(
                alloc_domain + [("state", "=", "confirmed")]),
            "draft": Allocation.search_count(
                alloc_domain + [("state", "=", "draft")]),
            "vacated": Allocation.search_count(
                alloc_domain + [("state", "=", "vacated")]),
            "ending_soon_count": Allocation.search_count(
                alloc_domain + [("state", "=", "confirmed"),
                                ("date_to", ">=", today),
                                ("date_to", "<=", soon)]),
            "recent": [{
                "id": a["id"],
                "code": a["code"],
                "student": (
                    a["enrollment_id"][1] if a["enrollment_id"] else ""),
                "room": a["room_id"][1] if a["room_id"] else "",
                "property": a["property_id"][1] if a["property_id"] else "",
                "date_from": fields.Date.to_string(a["date_from"]),
                "state": a["state"],
                "fee_due": a["fee_due"],
            } for a in recent],
            "ending_soon": [{
                "id": a["id"],
                "student": (
                    a["enrollment_id"][1] if a["enrollment_id"] else ""),
                "room": a["room_id"][1] if a["room_id"] else "",
                "date_to": fields.Date.to_string(a["date_to"]),
                "days_left": (a["date_to"] - today).days,
            } for a in ending],
        }

    @api.model
    def _get_fee_data(self, invoice_domain, today, month_start):
        """Outstanding, overdue and collected hostel fees with a 6-month
        trend.
        """
        Move = self.env["account.move"]
        unpaid_domain = invoice_domain + [
            ("payment_state", "in", ("not_paid", "partial"))]
        unpaid = Move.search_read(
            unpaid_domain,
            ["partner_id", "room_id", "invoice_date_due", "amount_residual"],
            order="invoice_date_due, id")
        outstanding = sum(m["amount_residual"] for m in unpaid)
        overdue = [m for m in unpaid
                   if m["invoice_date_due"] and m["invoice_date_due"] < today]
        overdue_amount = sum(m["amount_residual"] for m in overdue)

        # Billing trend: last 6 months, current month included.
        first_month = month_start - relativedelta(months=5)
        billed_moves = Move.search_read(
            invoice_domain + [("invoice_date", ">=", first_month)],
            ["invoice_date", "amount_total", "amount_residual"])
        trend = []
        for offset in range(5, -1, -1):
            start = month_start - relativedelta(months=offset)
            end = start + relativedelta(months=1)
            billed = collected = 0.0
            for move in billed_moves:
                if start <= move["invoice_date"] < end:
                    billed += move["amount_total"]
                    collected += (
                        move["amount_total"] - move["amount_residual"])
            trend.append({
                "label": start.strftime("%b"),
                "billed": billed,
                "collected": collected,
            })
        this_month = trend[-1]
        return {
            "outstanding": outstanding,
            "unpaid_count": len(unpaid),
            "overdue_amount": overdue_amount,
            "overdue_count": len(overdue),
            "billed_month": this_month["billed"],
            "collected_month": this_month["collected"],
            "collection_rate": round(
                this_month["collected"] * 100.0 / this_month["billed"], 1
            ) if this_month["billed"] else 0.0,
            "trend": trend,
            "overdue": [{
                "id": m["id"],
                "student": m["partner_id"][1] if m["partner_id"] else "",
                "room": m["room_id"][1] if m["room_id"] else "",
                "due_date": fields.Date.to_string(m["invoice_date_due"]),
                "days_overdue": (today - m["invoice_date_due"]).days,
                "amount": m["amount_residual"],
            } for m in overdue[:6]],
        }
