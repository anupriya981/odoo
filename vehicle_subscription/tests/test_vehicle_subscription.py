# -*- coding: utf-8 -*-
#############################################################################
#
#    Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2026-TODAY Cybrosys Technologies(<https://www.cybrosys.com>)
#    Author: Cybrosys Techno Solutions(<https://www.cybrosys.com>)
#
#    You can modify it under the terms of the GNU AFFERO
#    GENERAL PUBLIC LICENSE (AGPL v3), Version 3.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU AFFERO GENERAL PUBLIC LICENSE (AGPL v3) for more details.
#
#    You should have received a copy of the GNU AFFERO GENERAL PUBLIC LICENSE
#    (AGPL v3) along with this program.
#    If not, see <http://www.gnu.org/licenses/>.
#
#############################################################################
from datetime import timedelta
from odoo import fields
from odoo.tests import common, tagged
from odoo.tests.common import mute_logger
from odoo.exceptions import ValidationError, UserError


@tagged('post_install', '-at_install')
class TestVehicleSubscription(common.TransactionCase):
    """Test cases for the vehicle_subscription module.

    Covers:
        - Fleet subscription duration and price computation.
        - Date validation constraints on fleet.subscription and vehicle.insurance.
        - Invoicing flow from subscription (action_invoice).
        - Monthly subscription payment term selection.
        - Subscription change request (subscription.request) approval logic.
        - Subscription change request with no active subscription raises UserError.
        - Cancellation request (cancellation.request) state transition.
        - Cancellation approval flow (invoice generation, no paid amount).
        - fleet.subscription.action_cancel flow (refund creation).
        - Extra price computations: without fuel, with fuel, zero mileage.
        - Cron job for subscription expiry.
        - uptodate_price and cancel_duration computations.
        - vehicle.insurance insurance_amount and name computation.
        - Payment term monthly installments.
    """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        # ── Partners ──────────────────────────────────────────────────────────
        cls.partner = cls.env['res.partner'].create({
            'name': 'Subscription Customer',
            'email': 'customer@test.com',
        })

        # ── Fleet: brand / model / vehicles ───────────────────────────────────
        cls.brand = cls.env['fleet.vehicle.model.brand'].create({
            'name': 'Test Brand',
        })

        cls.model = cls.env['fleet.vehicle.model'].create({
            'name': 'Test Model',
            'brand_id': cls.brand.id,
            'seats': 5,
            'mileage': 10.0,
        })

        cls.vehicle = cls.env['fleet.vehicle'].create({
            'model_id': cls.model.id,
            'license_plate': 'TEST-001',
            'subscription_price': 50.0,  # 50 per day
            'free_km': 100,
        })

        cls.vehicle_2 = cls.env['fleet.vehicle'].create({
            'model_id': cls.model.id,
            'license_plate': 'TEST-002',
            'subscription_price': 60.0,
            'free_km': 100,
        })

        # ── Insurance type with two coverage lines ─────────────────────────────
        cls.ins_type = cls.env['insurance.type'].create({
            'name': 'Full Coverage',
        })
        cls.env['insurance.coverage'].create({
            'description': 'Theft',
            'coverage_price': 100.0,
            'coverage_id': cls.ins_type.id,
        })
        cls.env['insurance.coverage'].create({
            'description': 'Collision',
            'coverage_price': 150.0,
            'coverage_id': cls.ins_type.id,
        })

        # ── Vehicle insurance record ───────────────────────────────────────────
        cls.today = fields.Date.today()
        cls.vehicle_ins = cls.env['vehicle.insurance'].create({
            'vehicle_id': cls.vehicle.id,
            'insurance_type_id': cls.ins_type.id,
            'start_date': cls.today,
            'end_date': cls.today + timedelta(days=365),
        })

    # ─────────────────────────────────────────────────────────────────────────
    # 01 – Duration computation
    # ─────────────────────────────────────────────────────────────────────────
    def test_01_subscription_duration(self):
        """Test duration computation on fleet.subscription."""
        sub = self.env['fleet.subscription'].create({
            'vehicle_id': self.vehicle.id,
            'customer_id': self.partner.id,
            'start_date': self.today,
            'end_date': self.today + timedelta(days=10),
        })
        self.assertEqual(sub.duration, 10, "Duration should be 10 days")

    # ─────────────────────────────────────────────────────────────────────────
    # 02 – Price computation (days * per-day + insurance amount)
    # ─────────────────────────────────────────────────────────────────────────
    def test_02_subscription_price(self):
        """Test price computation (duration * per_day_price + insurance).

        Duration: 10 days. Vehicle price: 50/day. Insurance: 100+150=250.
        Expected: 10 * 50 + 250 = 750.
        """
        sub = self.env['fleet.subscription'].create({
            'vehicle_id': self.vehicle.id,
            'customer_id': self.partner.id,
            'insurance_type_id': self.vehicle_ins.id,
            'start_date': self.today,
            'end_date': self.today + timedelta(days=10),
        })
        self.assertEqual(sub.price, 750.0, "Price should be 750.0")

    # ─────────────────────────────────────────────────────────────────────────
    # 03 – Date constraint on fleet.subscription
    # ─────────────────────────────────────────────────────────────────────────
    def test_03_date_validation_constraint(self):
        """Test that start_date > end_date raises ValidationError."""
        with mute_logger('odoo.sql_db'):
            with self.assertRaises(ValidationError):
                with self.cr.savepoint():
                    self.env['fleet.subscription'].create({
                        'vehicle_id': self.vehicle.id,
                        'customer_id': self.partner.id,
                        'start_date': self.today + timedelta(days=5),
                        'end_date': self.today,
                    })

    # ─────────────────────────────────────────────────────────────────────────
    # 04 – action_invoice creates a sale order
    # ─────────────────────────────────────────────────────────────────────────
    def test_04_action_invoice(self):
        """Test that action_invoice creates a sale order correctly."""
        sub = self.env['fleet.subscription'].create({
            'vehicle_id': self.vehicle.id,
            'customer_id': self.partner.id,
            'insurance_type_id': self.vehicle_ins.id,
            'start_date': self.today,
            'end_date': self.today + timedelta(days=10),
        })
        sub.action_invoice()
        self.assertTrue(sub.sale_id, "Sale order should be created")
        self.assertEqual(sub.state, 'subscribed', "State should be 'subscribed'")
        self.assertEqual(sub.sale_id.partner_id, self.partner,
                         "Sale order partner should match the subscription customer")
        self.assertEqual(len(sub.sale_id.order_line), 1,
                         "Sale order should have exactly one order line")
        self.assertEqual(
            sub.sale_id.order_line[0].price_unit,
            sub.price + sub.extra_price,
            "Sale order line price_unit should equal price + extra_price"
        )

    # ─────────────────────────────────────────────────────────────────────────
    # 05 – Subscription change request approval
    # ─────────────────────────────────────────────────────────────────────────
    def test_05_subscription_request_approval(self):
        """Test approving a subscription (vehicle change) request."""
        sub = self.env['fleet.subscription'].create({
            'vehicle_id': self.vehicle.id,
            'customer_id': self.partner.id,
            'start_date': self.today,
            'end_date': self.today + timedelta(days=10),
            'state': 'subscribed',
        })
        sub.action_invoice()

        req = self.env['subscription.request'].create({
            'customer_id': self.partner.id,
            'current_vehicle_id': self.vehicle.id,
            'new_vehicle_id': self.vehicle_2.id,
            'reason_to_change': 'Upgrade',
        })
        req.action_approve()
        # Recomputing vehicle_ids must not reset state
        _ = req.vehicle_ids
        self.assertEqual(req.state, 'approved',
                         "Subscription request state should remain 'approved'")
        self.assertEqual(sub.vehicle_id.id, self.vehicle_2.id,
                         "Subscription vehicle should be updated to vehicle_2")
        self.assertEqual(sub.sale_id.order_line[0].name, self.vehicle_2.name,
                         "Sale order line name should reflect the new vehicle")

    # ─────────────────────────────────────────────────────────────────────────
    # 06 – Extra price without fuel
    # ─────────────────────────────────────────────────────────────────────────
    def test_06_extra_price_without_fuel(self):
        """Test extra price computation without fuel choice.

        Formula: extra_km * charge_km = 10 * 15 = 150.
        """
        sub = self.env['fleet.subscription'].create({
            'vehicle_id': self.vehicle.id,
            'customer_id': self.partner.id,
            'start_date': self.today,
            'end_date': self.today + timedelta(days=10),
            'fuel': 'without_fuel',
            'extra_km': 10,
            'charge_km': 15,
        })
        self.assertEqual(sub.extra_price, 150.0,
                         "Extra price (without fuel) should be extra_km * charge_km")

    # ─────────────────────────────────────────────────────────────────────────
    # 07 – Cancellation request flow (no paid amount → new invoice created)
    # ─────────────────────────────────────────────────────────────────────────
    def test_07_cancellation_request_flow(self):
        """Test approving a cancellation request when no payment has been made.

        When no paid invoices exist the else-branch in action_approve creates
        a fresh out_invoice for the period used (cancellation_date – start_date).
        """
        sub = self.env['fleet.subscription'].create({
            'vehicle_id': self.vehicle.id,
            'customer_id': self.partner.id,
            'start_date': self.today - timedelta(days=5),  # 5 days used
            'end_date': self.today + timedelta(days=5),    # 10 days total
            'state': 'subscribed',
        })
        sub.action_invoice()

        cancel_req = self.env['cancellation.request'].create({
            'vehicle_id': self.vehicle.id,
            'customer_id': self.partner.id,
            'date': self.today,
            'reason': 'Not needed anymore',
        })
        cancel_req.action_approve()

        self.assertEqual(cancel_req.state, 'approved',
                         "Cancellation request state should be 'approved'")

        # In the no-paid-amount branch a new invoice is linked to subscription
        all_invoices = sub.invoice_ids | sub.sale_id.invoice_ids
        self.assertTrue(all_invoices,
                        "At least one invoice should be created after cancellation approval")
        invoice = all_invoices[0]
        self.assertEqual(invoice.partner_id, self.partner,
                         "Invoice partner should match the customer")
        self.assertEqual(invoice.move_type, 'out_invoice',
                         "Generated document should be an out_invoice")

    # ─────────────────────────────────────────────────────────────────────────
    # 08 – Monthly payment term has correct installment lines
    # ─────────────────────────────────────────────────────────────────────────
    def test_08_payment_term_monthly_payment(self):
        """Test that the 4-month payment term has correct installment days."""
        pay_term = self.env.ref('vehicle_subscription.account_payment_term_monthly_payment')
        self.assertTrue(pay_term, "Monthly Payment term should exist")
        self.assertEqual(len(pay_term.line_ids), 4, "Should have 4 installment lines")
        due_days = [line.nb_days for line in pay_term.line_ids]
        self.assertEqual(due_days, [0, 30, 60, 90],
                         "Installment days should be [0, 30, 60, 90]")

    # ─────────────────────────────────────────────────────────────────────────
    # 09 – Extra price with fuel (normal mileage)
    # ─────────────────────────────────────────────────────────────────────────
    def test_09_extra_price_with_fuel(self):
        """Test extra price computation with fuel choice.

        Formula: (extra_km / mileage) * fuel_rate = (100 / 10) * 2 = 20.0.
        """
        sub = self.env['fleet.subscription'].create({
            'vehicle_id': self.vehicle.id,
            'customer_id': self.partner.id,
            'start_date': self.today,
            'end_date': self.today + timedelta(days=10),
            'fuel': 'with_fuel',
            'extra_km': 100,
            'mileage': 10,
            'fuel_rate': 2,
        })
        self.assertEqual(sub.extra_price, 20.0,
                         "Extra price with fuel should be (extra_km / mileage) * fuel_rate")

    # ─────────────────────────────────────────────────────────────────────────
    # 10 – Extra price with fuel, zero mileage (safe fallback)
    # ─────────────────────────────────────────────────────────────────────────
    def test_10_extra_price_with_fuel_zero_mileage(self):
        """Test extra price computation with fuel when mileage is 0 (no div-by-zero).

        'mileage' on fleet.subscription is a related field from
        vehicle_id.model_id.mileage, so it cannot be overridden on create.
        We must use a vehicle whose model has mileage=0.
        """
        # Create a model with mileage explicitly set to 0
        zero_mileage_model = self.env['fleet.vehicle.model'].create({
            'name': 'Zero Mileage Model',
            'brand_id': self.brand.id,
            'seats': 4,
            'mileage': 0.0,
        })
        zero_mileage_vehicle = self.env['fleet.vehicle'].create({
            'model_id': zero_mileage_model.id,
            'license_plate': 'ZERO-001',
            'subscription_price': 50.0,
            'free_km': 100,
        })
        sub = self.env['fleet.subscription'].create({
            'vehicle_id': zero_mileage_vehicle.id,
            'customer_id': self.partner.id,
            'start_date': self.today,
            'end_date': self.today + timedelta(days=10),
            'fuel': 'with_fuel',
            'extra_km': 100,
            'fuel_rate': 2,
        })
        # mileage is 0 (from the model) → _compute_extra_price falls back to 0.0
        self.assertEqual(sub.extra_price, 0.0,
                         "Extra price should safely fall back to 0.0 when mileage is 0")

    # ─────────────────────────────────────────────────────────────────────────
    # 11 – Cron marks expired subscriptions
    # ─────────────────────────────────────────────────────────────────────────
    def test_11_cron_check_subscription_expiry(self):
        """Test that _cron_check_subscription_expiry marks expired subscriptions."""
        sub = self.env['fleet.subscription'].create({
            'vehicle_id': self.vehicle.id,
            'customer_id': self.partner.id,
            'start_date': self.today - timedelta(days=20),
            'end_date': self.today - timedelta(days=5),
            'state': 'subscribed',
        })
        self.env['fleet.subscription']._cron_check_subscription_expiry()
        self.assertEqual(sub.state, 'expired',
                         "Expired subscription should have state 'expired' after cron run")

    # ─────────────────────────────────────────────────────────────────────────
    # 12 – vehicle.insurance: amount and name computation
    # ─────────────────────────────────────────────────────────────────────────
    def test_12_vehicle_insurance_amount(self):
        """Test that vehicle.insurance computes insurance_amount from coverage lines."""
        # Theft 100 + Collision 150 = 250
        self.assertEqual(
            self.vehicle_ins.insurance_amount, 250.0,
            "insurance_amount should be sum of all coverage_price values"
        )

    def test_13_vehicle_insurance_name(self):
        """Test that vehicle.insurance._compute_name gives '<type> / <vehicle>'."""
        expected = f"{self.ins_type.name} / {self.vehicle.name}"
        self.assertEqual(
            self.vehicle_ins.name, expected,
            "Insurance name should be '<insurance_type> / <vehicle>'"
        )

    # ─────────────────────────────────────────────────────────────────────────
    # 13 – vehicle.insurance date constraint
    # ─────────────────────────────────────────────────────────────────────────
    def test_14_vehicle_insurance_date_constraint(self):
        """Test that start_date > end_date on vehicle.insurance raises ValidationError."""
        with mute_logger('odoo.sql_db'):
            with self.assertRaises(ValidationError):
                with self.cr.savepoint():
                    self.env['vehicle.insurance'].create({
                        'vehicle_id': self.vehicle.id,
                        'insurance_type_id': self.ins_type.id,
                        'start_date': self.today + timedelta(days=10),
                        'end_date': self.today,
                    })

    # ─────────────────────────────────────────────────────────────────────────
    # 14 – cancel_duration computation
    # ─────────────────────────────────────────────────────────────────────────
    def test_15_cancel_duration(self):
        """Test cancel_duration is computed as (cancellation_date - start_date).days."""
        sub = self.env['fleet.subscription'].create({
            'vehicle_id': self.vehicle.id,
            'customer_id': self.partner.id,
            'start_date': self.today,
            'end_date': self.today + timedelta(days=10),
            'cancellation_date': self.today + timedelta(days=4),
        })
        self.assertEqual(sub.cancel_duration, 4,
                         "cancel_duration should be 4 days from start to cancellation_date")

    # ─────────────────────────────────────────────────────────────────────────
    # 15 – Monthly subscription uses the payment term
    # ─────────────────────────────────────────────────────────────────────────
    def test_16_monthly_subscription_payment_term(self):
        """Test that action_invoice attaches the monthly payment term when
        is_monthly_subscription is True."""
        pay_term = self.env.ref('vehicle_subscription.account_payment_term_monthly_payment')
        sub = self.env['fleet.subscription'].create({
            'vehicle_id': self.vehicle.id,
            'customer_id': self.partner.id,
            'start_date': self.today,
            'end_date': self.today + timedelta(days=30),
            'is_monthly_subscription': True,
        })
        sub.action_invoice()
        self.assertEqual(
            sub.sale_id.payment_term_id.id, pay_term.id,
            "Monthly subscription sale order should use the monthly payment term"
        )

    def test_17_non_monthly_subscription_no_payment_term(self):
        """Test that action_invoice does NOT attach a payment term for a
        non-monthly subscription."""
        sub = self.env['fleet.subscription'].create({
            'vehicle_id': self.vehicle.id,
            'customer_id': self.partner.id,
            'start_date': self.today,
            'end_date': self.today + timedelta(days=10),
            'is_monthly_subscription': False,
        })
        sub.action_invoice()
        self.assertFalse(
            sub.sale_id.payment_term_id,
            "Non-monthly subscription sale order should have no payment term"
        )

    # ─────────────────────────────────────────────────────────────────────────
    # 16 – subscription.request: no active subscription raises UserError
    # ─────────────────────────────────────────────────────────────────────────
    def test_18_subscription_request_no_active_subscription(self):
        """Test that approving a change request with no matching subscribed
        subscription raises a UserError."""
        req = self.env['subscription.request'].create({
            'customer_id': self.partner.id,
            'current_vehicle_id': self.vehicle.id,
            'new_vehicle_id': self.vehicle_2.id,
            'reason_to_change': 'No sub exists',
        })
        with self.assertRaises(UserError):
            req.action_approve()

    # ─────────────────────────────────────────────────────────────────────────
    # 17 – cancellation.request state: draft → to_approve
    # ─────────────────────────────────────────────────────────────────────────
    def test_19_cancellation_request_action_request(self):
        """Test that action_request moves cancellation.request from draft to
        to_approve."""
        cancel_req = self.env['cancellation.request'].create({
            'vehicle_id': self.vehicle.id,
            'customer_id': self.partner.id,
            'date': self.today,
            'reason': 'Testing state transition',
        })
        self.assertEqual(cancel_req.state, 'draft',
                         "Initial state should be 'draft'")
        cancel_req.action_request()
        self.assertEqual(cancel_req.state, 'to_approve',
                         "State should transition to 'to_approve' after action_request")

    # ─────────────────────────────────────────────────────────────────────────
    # 18 – subscription.request: _compute_vehicle_ids filters correctly
    # ─────────────────────────────────────────────────────────────────────────
    def test_20_subscription_request_vehicle_ids(self):
        """Test that _compute_vehicle_ids returns vehicles of the same model/brand,
        excluding the current vehicle."""
        req = self.env['subscription.request'].create({
            'customer_id': self.partner.id,
            'current_vehicle_id': self.vehicle.id,
            'new_vehicle_id': self.vehicle_2.id,
            'reason_to_change': 'Model check',
        })
        self.assertIn(self.vehicle_2, req.vehicle_ids,
                      "vehicle_2 (same model) should be in vehicle_ids")
        self.assertNotIn(self.vehicle, req.vehicle_ids,
                         "Current vehicle should be excluded from vehicle_ids")

    # ─────────────────────────────────────────────────────────────────────────
    # 19 – fleet.subscription.action_cancel: refund when invoiced > uptodate
    # ─────────────────────────────────────────────────────────────────────────
    def test_21_action_cancel_creates_refund(self):
        """Test fleet.subscription.action_cancel creates a credit note (refund)
        when the invoiced amount exceeds the pro-rated uptodate_price.

        Odoo 20: account.payment has no direct 'line_ids' field; journal entries
        live on payment.move_id.line_ids. We use account.payment.register
        (the standard Odoo 20 wizard) with dont_redirect_to_payments=True so it
        returns True instead of an action dict, keeping the test clean.
        """
        sub = self.env['fleet.subscription'].create({
            'vehicle_id': self.vehicle.id,
            'customer_id': self.partner.id,
            'start_date': self.today - timedelta(days=10),
            'end_date': self.today + timedelta(days=10),  # 20-day sub
            'state': 'subscribed',
            'cancellation_date': self.today,
        })
        sub.action_invoice()

        # Build an invoice for the full 20-day price so that
        # invoiced_amount > uptodate_price (only 10 of 20 days used).
        product_tmpl_id = self.env.ref(
            'vehicle_subscription.product_template_vehicle_subscription_form').id
        product_id = self.env['product.product'].search(
            [('product_tmpl_id', '=', product_tmpl_id)], limit=1)

        inv = self.env['account.move'].create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_date': self.today,
            'invoice_line_ids': [(0, 0, {
                'product_id': product_id.id,
                'name': sub.vehicle_id.name,
                'price_unit': sub.price,   # full 20-day price
                'quantity': 1,
            })],
        })
        inv.action_post()

        # Odoo 20: use account.payment.register wizard to pay + auto-reconcile.
        # dont_redirect_to_payments=True makes action_create_payments return True
        # (not an act_window dict), which is cleaner inside a test.
        self.env['account.payment.register'].with_context(
            active_model='account.move',
            active_ids=inv.ids,
            dont_redirect_to_payments=True,
        ).create({
            'payment_date': self.today,
        }).action_create_payments()

        # The wizard reconciles immediately; payment_state should now be 'paid'.
        self.assertEqual(inv.payment_state, 'paid',
                         "Invoice should be 'paid' after payment.register")

        # Link the paid invoice to the subscription so action_cancel can find it.
        sub.invoice_ids = [(4, inv.id)]

        # invoiced_amount (full price) > uptodate_price (10/20 days) → refund branch
        sub.action_cancel()

        self.assertTrue(sub.refund_id,
                        "A credit note should be created when invoiced > uptodate_price")
        self.assertEqual(sub.refund_id.move_type, 'out_refund',
                         "Created document should be an out_refund")
        self.assertEqual(sub.state, 'cancel',
                         "Subscription state should be 'cancel' after action_cancel")
