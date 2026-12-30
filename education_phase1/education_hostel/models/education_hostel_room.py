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
"""Hostel Room, Room Types, and Amenities models."""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class EducationHostelRoom(models.Model):
    """A single room inside a hostel property."""

    _name = "education.hostel.room"
    _description = "Hostel Room"
    _rec_name = "room_no"
    _order = "property_id, room_no"

    # ── 1. Basic Fields ───────────────────────────────────────────────────
    room_no = fields.Char(
        string="Room No.",
        copy=False,
        help="Room number or designation within the property.",
    )
    capacity = fields.Integer(
        string="Capacity",
        default=1,
        help="Maximum number of student beds in this room.",
    )
    is_maintenance = fields.Boolean(
        string="Under Maintenance",
        help="Check if the room is currently under maintenance or repair.",
    )
    active = fields.Boolean(
        string="Active",
        default=True,
        help="Set to false to archive this room.",
    )

    # ── 2. Relational Fields ──────────────────────────────────────────────
    property_id = fields.Many2one(
        comodel_name="education.hostel.property",
        string="Property",
        required=True,
        ondelete="cascade",
        help="Hostel property or building where this room is located.",
    )
    room_type_id = fields.Many2one(
        comodel_name="education.hostel.room.type",
        string="Type",
        required=True,
        ondelete="restrict",
        help="Classification and standard type of the room.",
    )
    allocation_ids = fields.One2many(
        comodel_name="education.hostel.allocation",
        inverse_name="room_id",
        string="Allocations",
        help="Student allocation records associated with this room.",
    )
    invoice_ids = fields.One2many(
        comodel_name="account.move",
        inverse_name="room_id",
        string="Invoices",
        help="Fee invoices generated for allocations in this room.",
    )
    amenity_ids = fields.Many2many(
        comodel_name="education.hostel.room.amenities",
        string="Amenities",
        help="Amenities in the room",
    )

    # ── 3. Related Fields ─────────────────────────────────────────────────
    base_fee = fields.Float(
        string="Base Fee",
        related="room_type_id.fee",
        store=True,
        help="Base fee for room type",
    )
    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Institution",
        related="property_id.company_id",
        help="Educational institution owning this room.",
    )

    # ── 4. Computed Fields ────────────────────────────────────────────────
    occupied_beds = fields.Integer(
        string="Occupied Beds",
        compute="_compute_occupancy",
        store=True,
        help="Number of beds currently allocated to students.",
    )
    available_beds = fields.Integer(
        string="Available Beds",
        compute="_compute_occupancy",
        store=True,
        help="Number of vacant beds currently available for allocation.",
    )
    allocated_student_ids = fields.One2many(
        comodel_name="education.enrollment",
        inverse_name="room_id",
        string="Students",
        compute="_compute_occupancy",
        store=True,
        help="Students currently occupying this room.",
    )
    invoice_count = fields.Integer(
        string="Invoice Count",
        compute="_compute_invoice_count",
        help="Total number of invoices linked to this room.",
    )
    total_fee = fields.Float(
        string="Total Fee",
        compute="_compute_total_fee",
        store=True,
        help="Total fee for room (base_fee + amenity_fee)",
    )
    state = fields.Selection(
        selection=[
            ("available", "Available"),
            ("partially_occupied", "Partially Occupied"),
            ("occupied", "Fully Occupied"),
            ("maintenance", "Maintenance"),
        ],
        string="State",
        default="available",
        compute="_compute_occupancy",
        store=True,
        required=True,
        help="Current availability and occupancy status of the room.",
    )

    # ── 5. SQL Constraints ────────────────────────────────────────────────
    _unique_room_per_property = models.Constraint(
        "UNIQUE(property_id, room_no)",
        "Room number must be unique within the same property.",
    )

    # ── 6. Compute Methods ────────────────────────────────────────────────
    @api.depends("capacity", "is_maintenance", "allocation_ids.state",
                 "allocation_ids.enrollment_id")
    def _compute_occupancy(self):
        """Derive availability and allocated students from confirmed
        allocations."""
        for room in self:
            confirmed_allocations = room.allocation_ids.filtered(
                lambda allocation: allocation.state == "confirmed"
            )
            room.allocated_student_ids = confirmed_allocations.enrollment_id
            occupied_beds = len(confirmed_allocations)
            room.occupied_beds = occupied_beds
            room.available_beds = max(room.capacity - occupied_beds, 0)
            if room.is_maintenance:
                room.state = "maintenance"
            elif not occupied_beds:
                room.state = "available"
            elif occupied_beds < room.capacity:
                room.state = "partially_occupied"
            else:
                room.state = "occupied"

    @api.depends("base_fee", "amenity_ids.amenity_fee")
    def _compute_total_fee(self):
        """Compute total fee from base fee and amenities."""
        for room in self:
            room.total_fee = room.base_fee + sum(
                room.amenity_ids.mapped("amenity_fee"))

    @api.depends("invoice_ids")
    def _compute_invoice_count(self):
        """Count the invoices linked to each room."""
        for rec in self:
            rec.invoice_count = len(rec.invoice_ids)

    # ── 7. Constrains Methods ─────────────────────────────────────────────
    @api.constrains("capacity")
    def _check_capacity(self):
        """A room needs a capacity of at least one bed."""
        for room in self:
            if room.capacity < 1:
                raise ValidationError(
                    _("Room capacity must be at least one."))

    # ── 8. Action Methods ─────────────────────────────────────────────────
    def action_view_students(self):
        """View student details of current room."""
        self.ensure_one()
        return {
            "name": _("Students"),
            "type": "ir.actions.act_window",
            "res_model": "education.enrollment",
            "view_mode": "list,form",
            "domain": [("id", "in", self.allocated_student_ids.ids)],
        }

    def action_view_invoice(self):
        """View invoices for this specific room."""
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Invoices"),
            "view_mode": "list,form",
            "views": [
                (self.env.ref(
                    "education_hostel.account_move_view_list_inherit_hostel"
                    "").id,
                 "list"),
                (False, "form"),
            ],
            "res_model": "account.move",
            "domain": [("invoice_type", "=", "hostel_fee"),
                       ("room_id", "=", self.id)],
            "target": "current",
        }


class EducationHostelRoomAmenities(models.Model):
    """Room amenities available in hostel rooms."""

    _name = "education.hostel.room.amenities"
    _description = "Amenities"

    name = fields.Char(
        string="Name",
        required=True,
        help="Name of the room amenity or facility.",
    )
    amenity_fee = fields.Float(
        string="Fee",
        required=True,
        help="Fee for amenity",
    )


class EducationHostelRoomType(models.Model):
    """Room types for rooms in the hostel."""

    _name = "education.hostel.room.type"
    _description = "Room Types"

    name = fields.Char(
        string="Name",
        required=True,
        help="Name or classification of the room type.",
    )
    fee = fields.Float(
        string="Room Fee",
        required=True,
        help="Fee for specific room type",
    )
