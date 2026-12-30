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
"""Fleet Vehicle Model Extension for School Transport.

Extends standard fleet.vehicle records to link vehicles with school routes,
condition monitoring, and service tracking for student transportation.
"""

from odoo import api, fields, models

# A vehicle not serviced for longer than this is flagged as "service due"
# (same threshold as the Transport Dashboard).
SERVICE_DUE_DAYS = 180


class FleetVehicle(models.Model):
    """Extend Odoo Fleet vehicle with school transport fields."""

    # ── Model Attributes
    _inherit = "fleet.vehicle"
    _description = "Vehicle"

    # ── 1. Basic & Selection Fields
    is_school_vehicle = fields.Boolean(
        string="School Vehicle",
        default=False,
        help="Mark this vehicle as part of the school transport fleet.",
    )
    condition = fields.Selection(
        selection=[
            ("good", "Good"),
            ("fair", "Fair"),
            ("poor", "Poor"),
        ],
        string="Condition",
        default="good",
        help="Operational condition assessment of the vehicle.",
    )
    last_service_date = fields.Date(
        string="Last Service Date",
        help="Date on which the vehicle was last serviced or inspected.",
    )

    # ── 2. Relational Fields
    route_id = fields.Many2one(
        comodel_name="education.transport.route",
        string="Assigned Route",
        index=True,
        ondelete="set null",
        help="School transport route assigned to this vehicle.",
    )
    days_since_service = fields.Integer(
        string="Days Since Service",
        compute="_compute_service_status",
        help="Days elapsed since the last service. Zero when the vehicle "
             "has never been serviced.",
    )
    service_due = fields.Boolean(
        string="Service Due",
        compute="_compute_service_status",
        help="Ticked when the vehicle has never been serviced or was last "
             "serviced more than %d days ago." % SERVICE_DUE_DAYS,
    )

    # ── 2. Compute Methods
    @api.depends("last_service_date")
    def _compute_service_status(self):
        """Compute the days since the last service and whether it is due."""
        today = fields.Date.context_today(self)
        for vehicle in self:
            if vehicle.last_service_date:
                days = (today - vehicle.last_service_date).days
                vehicle.days_since_service = max(days, 0)
                vehicle.service_due = days > SERVICE_DUE_DAYS
            else:
                vehicle.days_since_service = 0
                vehicle.service_due = True

    # ── 3. Onchange Methods
    @api.onchange("route_id")
    def _onchange_route_id(self):
        """A vehicle assigned to a route becomes a school vehicle."""
        if self.route_id:
            self.is_school_vehicle = True

    @api.onchange("is_school_vehicle")
    def _onchange_is_school_vehicle(self):
        """A vehicle that is not a school vehicle has no route."""
        if not self.is_school_vehicle:
            self.route_id = False
