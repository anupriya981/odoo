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
"""Hostel Property (Building / Block) model."""

from odoo import api, fields, models, _


class EducationHostelProperty(models.Model):
    """A physical hostel building / block managed by the institution."""

    _name = "education.hostel.property"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _description = "Hostel Property"
    _order = "name"

    # ── 1. Basic Fields ───────────────────────────────────────────────────
    name = fields.Char(
        string="Property Name",
        required=True,
        help="Name or title of the hostel property or building.",
    )
    block = fields.Char(
        string="Block / Wing",
        help="Block, wing, or section identifier within the property.",
    )
    active = fields.Boolean(
        string="Active",
        default=True,
        help="Set to false to archive this hostel property.",
    )

    # ── 2. Relational Fields ──────────────────────────────────────────────
    warden_id = fields.Many2one(
        comodel_name="hr.employee",
        string="Warden",
        ondelete="restrict",
        tracking=True,
        help="Faculty or staff member assigned as the hostel warden.",
    )
    room_ids = fields.One2many(
        comodel_name="education.hostel.room",
        inverse_name="property_id",
        string="Rooms",
        help="List of rooms belonging to this hostel property.",
    )
    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Institution",
        default=lambda self: self.env.company,
        required=True,
        help="Educational institution or company owning this hostel.",
    )

    # ── 3. Computed Fields ────────────────────────────────────────────────
    total_capacity = fields.Integer(
        string="Total Capacity",
        compute="_compute_total_capacity",
        store=True,
        readonly=True,
        help="Combined student bed capacity across all rooms.",
    )
    room_count = fields.Integer(
        string="Total Rooms",
        compute="_compute_room_counts",
        store=True,
        help="Total number of rooms in this hostel property.",
    )
    occupied_count = fields.Integer(
        string="Occupied",
        compute="_compute_room_counts",
        store=True,
        help="Number of rooms currently occupied.",
    )

    # ── 4. Compute Methods ────────────────────────────────────────────────
    @api.depends("room_ids.capacity")
    def _compute_total_capacity(self):
        """Total beds of the property: the sum of its room capacities."""
        for rec in self:
            rec.total_capacity = sum(rec.room_ids.mapped("capacity"))

    @api.depends("room_ids", "room_ids.state")
    def _compute_room_counts(self):
        """Count the rooms and the occupied rooms of each property."""
        for rec in self:
            rec.room_count = len(rec.room_ids)
            rec.occupied_count = len(
                rec.room_ids.filtered(
                    lambda room: room.state in ("partially_occupied",
                                                "occupied")
                )
            )

    # ── 5. Action Methods ─────────────────────────────────────────────────
    def action_view_allocations(self):
        """Open confirmed allocations for rooms in this hostel property."""
        self.ensure_one()
        room_ids = self.room_ids.ids
        return {
            "type": "ir.actions.act_window",
            "name": _("Occupied Allocations — %s", self.name),
            "res_model": "education.hostel.allocation",
            "view_mode": "list",
            "domain": [
                ("room_id", "in", room_ids),
                ("state", "=", "confirmed"),
            ],
            "context": {
                "default_room_id": room_ids[0] if len(
                    room_ids) == 1 else False,
            },
        }
