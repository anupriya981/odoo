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
"""Transport Stop Model."""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class EducationTransportStop(models.Model):
    """Individual pickup/drop stop on a route."""

    # ── Model Attributes
    _name = "education.transport.stop"
    _description = "Transport Stop"
    _order = "route_id, sequence, name"
    _check_company_auto = True

    # ── 1. Special Fields
    name = fields.Char(
        string="Stop Name",
        required=True,
        help="Name or landmark of the stop location.",
    )
    sequence = fields.Integer(
        string="Sequence",
        default=10,
        help="Order of the stop along the route.",
    )
    active = fields.Boolean(
        string="Active",
        default=True,
        help="Set to false to archive the stop.",
    )

    # ── 2. Basic Fields
    fee = fields.Float(
        string="Transport Fee",
        default=1.0,
        required=True,
        help="Fee charged for transport to/from this stop.",
    )
    pickup_time = fields.Float(
        string="Pickup Time",
        help="24-hour format, e.g. 7.5 = 07:30.",
    )
    drop_time = fields.Float(
        string="Drop Time",
        help="24-hour format, e.g. 15.75 = 15:45.",
    )
    distance_km = fields.Float(
        string="Distance (km)",
        help="Distance in kilometers from the route starting point.",
    )

    # ── 3. Relational Fields
    route_id = fields.Many2one(
        comodel_name="education.transport.route",
        string="Route",
        required=True,
        ondelete="cascade",
        index=True,
        help="Parent transport route.",
        check_company=True,
    )

    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Institution",
        related="route_id.company_id",
        help="Educational institution or company owning this stop.",
    )

    # ── 4. Constraints
    _route_stop_uniq = models.Constraint(
        "UNIQUE(route_id, name)",
        "Stop name must be unique per route.",
    )

    @api.constrains("fee")
    def _check_fee(self):
        """The transport fee of a stop must be at least 1."""
        for rec in self:
            if rec.fee < 1:
                raise ValidationError(_("Transport fee must be at least 1."))

    @api.constrains("distance_km")
    def _check_distance_km(self):
        """The distance of a stop cannot be negative."""
        for rec in self:
            if rec.distance_km < 0:
                raise ValidationError(_("Distance cannot be negative."))

    @api.constrains("pickup_time", "drop_time")
    def _check_times(self):
        """Pickup and drop times must be between 00:00 and 23:59."""
        for rec in self:
            if rec.pickup_time and not (0.0 <= rec.pickup_time < 24.0):
                raise ValidationError(
                    _("Pickup time must be between 00:00 and 23:59."))
            if rec.drop_time and not (0.0 <= rec.drop_time < 24.0):
                raise ValidationError(
                    _("Drop time must be between 00:00 and 23:59."))
