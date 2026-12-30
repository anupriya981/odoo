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
"""Data provider for the Transport Dashboard client action."""

from dateutil.relativedelta import relativedelta

from odoo import api, fields, models
from odoo.exceptions import UserError

SERVICE_DUE_DAYS = 180


class EducationTransportDashboard(models.AbstractModel):
    """Aggregates fleet, route, student and fee figures for the dashboard.

    Everything is read with the current user's rights (no sudo), so record
    rules (multi-company) are respected automatically.
    """

    _name = "education.transport.dashboard"
    _description = "Transport Dashboard"

    @api.model
    def get_dashboard_data(self, route_id=False):
        """Return every figure shown on the dashboard.

        :param int route_id: optional transport route to filter on.
        :rtype: dict
        """
        route_id = int(route_id) if route_id else False
        today = fields.Date.context_today(self)
        month_start = today.replace(day=1)
        cutoff = today - relativedelta(days=SERVICE_DUE_DAYS)

        all_routes = self.env["education.transport.route"].search_read(
            [], ["name"], order="name")

        vehicle_domain = [("is_school_vehicle", "=", True)]
        assignment_domain = [("state", "=", "active")]
        invoice_domain = [
            ("invoice_type", "=", "transportation_fee"),
            ("move_type", "=", "out_invoice"),
            ("state", "=", "posted"),
        ]
        route_domain = []
        if route_id:
            vehicle_domain.append(("route_id", "=", route_id))
            assignment_domain.append(("route_id", "=", route_id))
            invoice_domain.append(("assignment_id.route_id", "=", route_id))
            route_domain.append(("id", "=", route_id))

        vehicles = self._get_vehicle_data(vehicle_domain, today, cutoff)
        routes = self._get_route_data(
            route_domain, assignment_domain, vehicles["rows"])
        return {
            "routes_filter": [{"id": r["id"], "name": r["name"]}
                              for r in all_routes],
            "currency": self._get_currency(),
            "service_cutoff": fields.Date.to_string(cutoff),
            "service_due_days": SERVICE_DUE_DAYS,
            "vehicles": vehicles,
            "routes": routes,
            "students": self._get_student_data(assignment_domain,
                                               route_domain),
            "fees": self._get_fee_data(invoice_domain, today, month_start),
            "vehicle_list_view_id": self._get_view_id(
                "education_transport.fleet_vehicle_view_list_transport"),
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
    def _get_view_id(self, xmlid):
        """Id of the view with the given xml id, or False when it is missing.
        """
        view = self.env.ref(xmlid, raise_if_not_found=False)
        return view.id if view else False

    @staticmethod
    def _fmt_time(value):
        """Convert a float hour (7.5) to HH:MM ('07:30')."""
        if not value:
            return ""
        hours, minutes = int(value), int(round((value - int(value)) * 60))
        if minutes == 60:
            hours, minutes = hours + 1, 0
        return "%02d:%02d" % (hours % 24, minutes)

    @api.model
    def _get_vehicle_data(self, vehicle_domain, today, cutoff):
        """Fleet figures: condition counts, service alerts and one row per
        vehicle.
        """
        Vehicle = self.env["fleet.vehicle"]
        vehicles = Vehicle.search_read(
            vehicle_domain,
            ["license_plate", "model_id", "driver_id", "route_id", "seats",
             "condition", "last_service_date"],
            order="license_plate")
        rows = []
        condition = {"good": 0, "fair": 0, "poor": 0}
        service_due = no_driver = no_route = 0
        total_seats = 0
        for veh in vehicles:
            last = veh["last_service_date"]
            is_due = not last or last < cutoff
            condition[veh["condition"] or "good"] += 1
            service_due += is_due
            no_driver += not veh["driver_id"]
            no_route += not veh["route_id"]
            total_seats += veh["seats"] or 0
            rows.append({
                "id": veh["id"],
                "plate": veh["license_plate"] or "—",
                "model": veh["model_id"][1] if veh["model_id"] else "",
                "driver": veh["driver_id"][1] if veh["driver_id"] else "",
                "route_id": veh["route_id"][0] if veh["route_id"] else False,
                "route": veh["route_id"][1] if veh["route_id"] else "",
                "seats": veh["seats"] or 0,
                "condition": veh["condition"] or "good",
                "last_service": fields.Date.to_string(last) if last else "",
                "days_since_service": (today - last).days if last else None,
                "service_due": is_due,
            })

        contract_count = 0
        fields_map = Vehicle._fields
        if ("contract_renewal_overdue" in fields_map
                and "contract_renewal_due_soon" in fields_map):
            try:
                contract_count = Vehicle.search_count(
                    vehicle_domain + [
                        "|",
                        ("contract_renewal_overdue", "=", True),
                        ("contract_renewal_due_soon", "=", True),
                    ])
            except (ValueError, UserError):
                contract_count = 0

        return {
            "count": len(rows),
            "total_seats": total_seats,
            "condition": condition,
            "service_due": service_due,
            "no_driver": no_driver,
            "no_route": no_route,
            "contract_alerts": contract_count,
            "rows": rows,
        }

    @api.model
    def _get_route_data(self, route_domain, assignment_domain,
                        vehicle_rows):
        """One row per route with its students, seats, vehicles and stops."""
        routes = self.env["education.transport.route"].search_read(
            route_domain, ["name"], order="name")
        route_ids = [r["id"] for r in routes]
        stops = self.env["education.transport.stop"].search_read(
            [("route_id", "in", route_ids)],
            ["name", "route_id", "pickup_time", "drop_time", "fee",
             "distance_km"])
        assignments = self.env["education.transport.assignment"].search_read(
            assignment_domain, ["route_id", "stop_id"])

        per_route = {}
        per_stop = {}
        for asg in assignments:
            per_route[asg["route_id"][0]] = per_route.get(
                asg["route_id"][0], 0) + 1
            per_stop[asg["stop_id"][0]] = per_stop.get(
                asg["stop_id"][0], 0) + 1

        stops_by_route = {}
        for stop in stops:
            stops_by_route.setdefault(stop["route_id"][0], []).append(stop)

        rows = []
        for route in routes:
            route_vehicles = [v for v in vehicle_rows
                              if v["route_id"] == route["id"]]
            seats = sum(v["seats"] for v in route_vehicles)
            students = per_route.get(route["id"], 0)
            route_stops = sorted(
                stops_by_route.get(route["id"], []),
                key=lambda s: (s["pickup_time"] or 99, s["id"]))
            rows.append({
                "id": route["id"],
                "name": route["name"],
                "students": students,
                "seats": seats,
                "utilisation": round(students * 100.0 / seats, 1)
                if seats else 0.0,
                "over_capacity": bool(seats and students > seats),
                "no_vehicle": not route_vehicles,
                "vehicles": route_vehicles,
                "stops": [{
                    "id": s["id"],
                    "name": s["name"],
                    "pickup": self._fmt_time(s["pickup_time"]),
                    "drop": self._fmt_time(s["drop_time"]),
                    "fee": s["fee"],
                    "distance": s["distance_km"],
                    "students": per_stop.get(s["id"], 0),
                } for s in route_stops],
            })
        return {
            "rows": rows,
            "count": len(rows),
            "stop_count": len(stops),
            "no_vehicle_ids": [r["id"] for r in rows if r["no_vehicle"]],
            "over_capacity_ids": [r["id"] for r in rows
                                  if r["over_capacity"]],
        }

    @api.model
    def _get_student_data(self, assignment_domain, route_domain):
        """Active student count and the most recent assignments."""
        Assignment = self.env["education.transport.assignment"]
        recent_domain = [(d[0], d[1], d[2]) for d in assignment_domain
                         if d[0] == "route_id"]
        recent = Assignment.search_read(
            recent_domain,
            ["student_name", "route_id", "stop_id", "from_date",
             "schedule_type", "state"],
            limit=8, order="id desc")
        return {
            "active": Assignment.search_count(assignment_domain),
            "recent": [{
                "id": a["id"],
                "student": a["student_name"] or "",
                "route": a["route_id"][1] if a["route_id"] else "",
                "stop": a["stop_id"][1] if a["stop_id"] else "",
                "from_date": fields.Date.to_string(a["from_date"])
                if a["from_date"] else "",
                "schedule_type": a["schedule_type"],
                "state": a["state"],
            } for a in recent],
        }

    @api.model
    def _get_fee_data(self, invoice_domain, today, month_start):
        """Outstanding, overdue and collected fees with a 6-month trend."""
        Move = self.env["account.move"]
        unpaid = Move.search_read(
            invoice_domain + [("payment_state", "in",
                               ("not_paid", "partial"))],
            ["partner_id", "assignment_id", "invoice_date_due",
             "amount_residual"],
            order="invoice_date_due, id")
        outstanding = sum(m["amount_residual"] for m in unpaid)
        overdue = [m for m in unpaid
                   if m["invoice_date_due"] and m["invoice_date_due"] < today]
        overdue_amount = sum(m["amount_residual"] for m in overdue)

        top = overdue[:6]
        assignment_ids = [m["assignment_id"][0] for m in top
                          if m["assignment_id"]]
        route_by_assignment = {
            a["id"]: a["route_id"][1] if a["route_id"] else ""
            for a in self.env["education.transport.assignment"].browse(
                assignment_ids).read(["route_id"])
        }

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
            trend.append({"label": start.strftime("%b"),
                          "billed": billed, "collected": collected})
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
                "route": route_by_assignment.get(
                    m["assignment_id"][0], "") if m["assignment_id"] else "",
                "days_overdue": (today - m["invoice_date_due"]).days,
                "amount": m["amount_residual"],
            } for m in top],
        }
