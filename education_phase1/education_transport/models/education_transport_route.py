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
"""Transport Route Model."""

from odoo import api, fields, models, _


class EducationTransportRoute(models.Model):
    """Bus/van route definition for student transport."""

    # ── Model Attributes
    # ──────────────────────────────────────────────────────
    _name = "education.transport.route"
    _description = "Transport Route"
    _order = "name"
    _check_company_auto = True

    # ── 1. Special Fields
    # ─────────────────────────────────────────────────────
    name = fields.Char(
        string="Route Name",
        required=True,
        index=True,
        help="Name or identifier of the transport route.",
    )
    active = fields.Boolean(
        string="Active",
        default=True,
        help="Set to false to archive the route.",
    )

    # ── 2. Basic Fields
    # ───────────────────────────────────────────────────────
    description = fields.Text(
        string="Description",
        help="Detailed route path and operational notes.",
    )

    # ── 3. Relational Fields
    # ──────────────────────────────────────────────────
    stop_ids = fields.One2many(
        comodel_name="education.transport.stop",
        inverse_name="route_id",
        string="Stops",
        help="Stops along this transport route.",
    )
    vehicle_ids = fields.One2many(
        comodel_name="fleet.vehicle",
        inverse_name="route_id",
        string="Vehicles",
        check_company=True,
        help="Vehicles assigned to this route.",
    )
    enrollment_ids = fields.Many2many(
        comodel_name="education.enrollment",
        string="Enrollments",
        help="Enrollments assigned to this route.",
    )
    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Institution",
        default=lambda self: self.env.company,
        help="Educational institution or company owning this route.",
    )
    # ── 4. Computed Fields
    # ────────────────────────────────────────────────────
    enrollment_count = fields.Integer(
        string="Enrollment Count",
        compute="_compute_enrollment_count",
        help="Total number of enrollments assigned to this route.",
    )
    stop_count = fields.Integer(
        string="Stop Count",
        compute="_compute_stop_count",
        store=True,
        help="Total number of stops on this route.",
    )
    vehicle_count = fields.Integer(
        string="Vehicles",
        compute="_compute_vehicle_count",
        store=True,
        help="Total number of vehicles assigned to this route.",
    )

    # ── 5. Constraints
    # ────────────────────────────────────────────────────────
    _name_uniq = models.Constraint(
        "UNIQUE(name)",
        "Route name must be unique.",
    )

    # ── 6. Compute Methods
    # ────────────────────────────────────────────────────
    @api.depends("stop_ids")
    def _compute_stop_count(self):
        """Count the stops of each route."""
        for rec in self:
            rec.stop_count = len(rec.stop_ids)

    @api.depends("vehicle_ids")
    def _compute_vehicle_count(self):
        """Count the vehicles assigned to each route."""
        for rec in self:
            rec.vehicle_count = len(rec.vehicle_ids)

    def _compute_enrollment_count(self):
        """Count the students enrolled on each route."""
        for rec in self:
            rec.enrollment_count = len(rec.enrollment_ids)

    # ── 7. Action Methods
    # ─────────────────────────────────────────────────────
    def action_view_stops(self):
        """Open the list of stops belonging to this route."""
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Stops"),
            "res_model": "education.transport.stop",
            "view_mode": "list",
            "domain": [("route_id", "=", self.id)],
            "context": {"default_route_id": self.id},
        }

    def action_view_vehicles(self):
        """Open the vehicles assigned to this route."""
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Vehicles"),
            "res_model": "fleet.vehicle",
            "view_mode": "list,form",
            "domain": [("route_id", "=", self.id)],
            "context": {
                "default_route_id": self.id,
                "default_is_school_vehicle": True,
            },
        }

    def action_view_enrollments(self):
        """Open the enrollments assigned to this route."""
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Enrollments"),
            "res_model": "education.enrollment",
            "view_mode": "list",
            "domain": [("id", "in", self.enrollment_ids.ids)],
            "context": {}
        }
