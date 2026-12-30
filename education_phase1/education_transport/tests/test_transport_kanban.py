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
"""Tests — transport kanban boards (vehicles and student assignments)."""

from datetime import timedelta

from odoo import fields
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestTransportKanban(TransactionCase):
    """Tests of the vehicle and assignment kanban boards."""

    def _vehicle(self, plate, **values):
        """Create a school vehicle with its own brand and model."""
        brand = self.env["fleet.vehicle.model.brand"].create(
            {"name": "Brand " + plate})
        model = self.env["fleet.vehicle.model"].create(
            {"name": "Model " + plate, "brand_id": brand.id})
        return self.env["fleet.vehicle"].create({
            "model_id": model.id,
            "license_plate": plate,
            "is_school_vehicle": True,
            **values,
        })

    def test_vehicle_action_uses_our_own_kanban(self):
        """The vehicles action uses our kanban, not the Fleet app's."""
        action = self.env.ref(
            "education_transport.fleet_vehicle_action_transport")
        self.assertEqual(action.view_mode.split(",")[:3],
                         ["kanban", "list", "form"])
        bound = {v.view_mode: v.view_id for v in action.view_ids}
        ours = self.env.ref(
            "education_transport.fleet_vehicle_view_kanban_transport")
        self.assertEqual(bound["kanban"], ours)
        # ... and not the Fleet app's own kanban
        self.assertNotEqual(
            bound["kanban"], self.env.ref("fleet.fleet_vehicle_view_kanban"))
        self.assertIn('default_group_by="condition"', ours.arch)

    def test_assignment_kanban_grouped_by_route(self):
        """The assignment kanban is grouped by route and not draggable."""
        action = self.env.ref(
            "education_transport.education_transport_assignment_action")
        self.assertEqual(action.view_mode.split(",")[:3],
                         ["kanban", "list", "form"])
        arch = self.env["education.transport.assignment"].get_view(
            view_type="kanban")["arch"]
        self.assertIn('default_group_by="route_id"', arch)
        self.assertIn('records_draggable="false"', arch)

    def test_service_status(self):
        """Days since service and the service-due flag are computed."""
        today = fields.Date.today()
        recent = self._vehicle(
            "KB-RECENT", last_service_date=today - timedelta(days=10))
        old = self._vehicle(
            "KB-OLD", last_service_date=today - timedelta(days=400))
        never = self._vehicle("KB-NEVER")
        self.assertEqual(recent.days_since_service, 10)
        self.assertFalse(recent.service_due)
        self.assertEqual(old.days_since_service, 400)
        self.assertTrue(old.service_due)
        self.assertTrue(never.service_due)
        self.assertEqual(never.days_since_service, 0)
