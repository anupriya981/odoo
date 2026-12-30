# -*- coding: utf-8 -*-
#############################################################################
#
#    Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2026-TODAY Cybrosys Technologies(<https://www.cybrosys.com>)
#    Author: Anupriya Ashok(<https://www.cybrosys.com>)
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
from datetime import datetime, timedelta
from odoo import fields, http
from odoo.http import request


class OnlineSubscription(http.Controller):
    """Online Vehicle subscription through website"""

    @http.route(['/online/subscription/city'], type='jsonrpc', auth="public",
                website=True)
    def get_city(self, **kwargs):
        """Calling this function using ajax rpc in order to get city
        based on state """
        states = request.env['res.country.state'].search_read([], ['name'])
        return states

    @http.route('/online/subscription', auth='public', website=True)
    def subscription_form(self):
        """This function will return vehicle  with which state is not null"""
        vehicle_id = request.env['fleet.vehicle'].sudo().search(
            [('states_id', '!=', False)])
        insurance_type = request.env['insurance.type'].sudo().search([])
        vals = {
            'states': vehicle_id.states_id,
            'all_states': request.env['res.country.state'].search_read(
                [], ['name']),
            'cities': [rec.location for rec in vehicle_id],
            'insurance_type': insurance_type,
        }
        return http.request.render('vehicle_subscription.subscription_form',
                                   vals)

    @http.route('/online/subscription/next', auth='public', website=True)
    def vehicle_form(self, **kw):
        """Redirect to corresponding templates according to the
        data provided by user in form page """
        if kw.get('start_date'):
            start_date = kw.get('start_date')
            end_date = kw.get('end_date')
            insurance = kw.get('insurance_type')
            seating_raw = kw.get('seating_capacity')
            try:
                insurance_id = int(insurance)
                seating_capacity = int(seating_raw) if seating_raw else 0
                start = datetime.strptime(start_date, '%Y-%m-%d').date()
                end = datetime.strptime(end_date, '%Y-%m-%d').date()
            except (ValueError, TypeError):
                return http.request.render(
                    'vehicle_subscription.subscription_vehicle_missing')
            if start > end:
                return http.request.render(
                    'vehicle_subscription.subscription_vehicle_missing')
            insurance_type = request.env['vehicle.insurance'].sudo().search(
                [('insurance_type_id.id', '=', insurance_id),
                 ('start_date', '<=', start), ('end_date', '>=', end)])
            insurance_amount = insurance_type[
                0].insurance_amount if insurance_type else 0
            vehicle_ids = insurance_type.vehicle_id
            subscribed_vehicle_id = (request.env['fleet.subscription'].sudo().
                                     search(
                [('state', '=', 'subscribed')]).vehicle_id)
            vehicle = request.env['fleet.vehicle'].sudo().search(
                [('id', 'in', vehicle_ids.ids),
                 ('seats', '>=', seating_capacity)])
            vehicle_id = vehicle.filtered(
                lambda v: v.id not in subscribed_vehicle_id.ids)
            state_id = kw.get('state_id', '')
            city = kw.get('city', '')
            if vehicle_id:
                for rec in vehicle_id:
                    rec.write({
                        'insurance': str(insurance_id),
                        'start': start,
                        'end': end,
                    })
                data = {
                    'vehicles': vehicle_id,
                    'amount': insurance_amount,
                    'customers': request.env.user.partner_id.name,
                    'city': city,
                    'state_id': state_id,
                    'seating_capacity': seating_capacity,
                    'insurance_type_id': insurance_id,
                }
                return http.request.render('vehicle_subscription.vehicle_form',
                                           data)
            else:
                return http.request.render(
                    'vehicle_subscription.subscription_vehicle_missing')
        else:
            return http.request.render(
                'vehicle_subscription.vehicle_form',
                {'vehicles': request.env['fleet.vehicle'], 'amount': 0})

    @http.route(['/online/subscription/book'], type='jsonrpc', auth="user",
                website=True)
    def get_vehicle(self, **kwargs):
        """Ajax RPC handler for booking vehicle subscription and
         creating corresponding invoices in the backend."""
        extra_km = kwargs.get('extra_km')
        product_template_id = (request.env.ref(
            'vehicle_subscription.product_template_vehicle_subscription_form').
                               id)
        product_id = request.env['product.product'].sudo().search(
            [('product_tmpl_id', '=', product_template_id)], limit=1)
        try:
            vehicle = int(kwargs.get('vehicle') or 0)
        except (ValueError, TypeError):
            vehicle = 0
        vehicle_id = request.env['fleet.vehicle'].sudo().browse(vehicle).exists()
        if not vehicle_id or not vehicle_id.start or not vehicle_id.end:
            return {'error': 'Invalid vehicle or subscription dates'}
        checked = kwargs.get('checked')
        try:
            invoice_type = int(kwargs.get('invoice') or 0)
        except (ValueError, TypeError):
            invoice_type = 0
        monthly_subscription = bool(kwargs.get('monthly_subscription'))
        customer_id = request.env.user.partner_id
        try:
            km = float(extra_km or 0.0)
        except (ValueError, TypeError):
            km = 0.0
        city = kwargs.get('city', '')
        state_id_val = kwargs.get('state_id', False)
        seating_capacity = kwargs.get('seating_capacity', 0)
        try:
            seating_cap = int(seating_capacity) if seating_capacity else 0
        except (ValueError, TypeError):
            seating_cap = 0
        insurance_type_id_val = kwargs.get('insurance_type_id', False)
        state_record = False
        country_record = False
        if state_id_val:
            try:
                state_id_int = int(state_id_val)
                state = request.env['res.country.state'].browse(
                    state_id_int).exists()
                state_record = state.id if state else False
                country_record = (
                    state.country_id.id if state and state.country_id else False
                )
            except (ValueError, TypeError):
                state_record = False
        insurance_record = self._resolve_vehicle_insurance(
            vehicle_id, insurance_type_id_val)
        subscribe = request.env['fleet.subscription'].sudo().create({
            'vehicle_id': vehicle_id.id,
            'customer_id': customer_id.id,
            'insurance_type_id': insurance_record.id if insurance_record else False,
            'start_date': vehicle_id.start,
            'end_date': vehicle_id.end,
            'extra_km': km,
            'is_monthly_subscription': monthly_subscription,
            'fuel': 'without_fuel' if not checked else 'with_fuel',
            'city': city,
            'state_id': state_record or False,
            'country_id': country_record or False,
            'seating_capacity': seating_cap,
        })
        subscribe.action_invoice()
        subscribe.sale_id.action_confirm()
        if invoice_type:
            invoices = subscribe.sale_id._create_invoices()
            invoices.action_post()
            invoices.is_subscription = True
            subscribe.invoice_ids = [
                fields.Command.link(inv.id) for inv in invoices
            ]
        else:
            subscribe.sale_id.invoice_status = 'invoiced'
            total_price = sum(
                subscribe.sale_id.order_line.mapped('price_unit'))
            duration = vehicle_id.duration
            per_day = total_price / duration if duration > 0 else 0.0
            start_date = vehicle_id.start
            end_date = vehicle_id.end
            next_invoice_day = start_date
            while start_date and end_date and next_invoice_day <= end_date:
                next_invoice_day = next_invoice_day + timedelta(days=30)
                if next_invoice_day <= end_date:
                    durations = (next_invoice_day - start_date).days
                    invoice_amount = per_day * durations
                else:
                    next_invoice_day = end_date
                    durations = (next_invoice_day - start_date).days
                    invoice_amount = (
                        per_day * durations if duration > 0 else total_price
                    )
                generate_invoice = request.env['account.move'].sudo().create({
                    'move_type': 'out_invoice',
                    'partner_id': customer_id.id,
                    'invoice_date': next_invoice_day,
                    'invoice_origin': subscribe.sale_id.name,
                    'invoice_line_ids': [fields.Command.create({
                        'product_id': product_id.id,
                        'name': vehicle_id.name,
                        'price_unit': invoice_amount,
                    })]
                })
                generate_invoice.is_subscription = True
                generate_invoice.action_post()
                subscribe.sale_id.invoice_ids = [
                    fields.Command.link(generate_invoice.id)]
                subscribe.invoice_ids = [
                    fields.Command.link(generate_invoice.id)]
                if next_invoice_day >= end_date:
                    break
                start_date = start_date + timedelta(days=30)
        values = {
            'subscription_id': subscribe.id
        }
        return values

    def _resolve_vehicle_insurance(self, vehicle, insurance_type_val=None):
        """Return matching vehicle.insurance record for a vehicle, or empty recordset."""
        ins_model = request.env['vehicle.insurance'].sudo()
        raw_val = insurance_type_val or vehicle.insurance
        if not raw_val:
            return ins_model
        try:
            ins_int = int(raw_val)
        except (ValueError, TypeError):
            return ins_model
        ins = ins_model.search(
            [('vehicle_id', '=', vehicle.id),
             ('insurance_type_id', '=', ins_int)],
            limit=1)
        if not ins:
            candidate = ins_model.browse(ins_int).exists()
            if candidate and candidate.vehicle_id == vehicle:
                ins = candidate
        return ins

    @http.route(['/next/vehicle', '/next/vehicle/<int:subscription_id>'],
                auth='user', website=True, type='http')
    def subscription_create(self, subscription_id=None):
        """Return template for successful subscription"""
        partner = request.env.user.partner_id
        domain = [
            ('customer_id', '=', partner.id),
            ('state', '=', 'subscribed'),
        ]
        if subscription_id:
            domain.append(('id', '=', subscription_id))
        current_vehicle = request.env['fleet.subscription'].sudo().search(
            domain, order='write_date desc', limit=1)
        context = {
            'vehicle_name': current_vehicle.vehicle_id.name if current_vehicle else '',
            'customer_name': partner.name,
        }
        return request.render('vehicle_subscription.subscription_form_success',
                              context)

    @http.route(['/online/subscription/with/fuel'], type='jsonrpc', auth="public",
                website=True)
    def get_with_fuel(self, **kwargs):
        """Calculate price for vehicle according to fuel type """
        try:
            vehicle_id = int(kwargs.get('vehicle') or 0)
        except (ValueError, TypeError):
            return '0.0'
        try:
            km = float(kwargs.get('extra_km') or 0.0)
        except (ValueError, TypeError):
            km = 0.0
        vehicle = request.env['fleet.vehicle'].sudo().browse(vehicle_id).exists()
        if not vehicle:
            return '0.0'
        ins = self._resolve_vehicle_insurance(vehicle)
        insurance_amount = ins.insurance_amount or 0.0
        base_price = (vehicle.duration * vehicle.subscription_price) + insurance_amount
        # Always initialise new_price before the conditional branch so it is
        # never undefined when mileage is 0 or km <= free_km.
        new_price = base_price
        if km > vehicle.free_km:
            if vehicle.mileage:
                new_price = base_price + (km / vehicle.mileage) * vehicle.fuel_rate
            # else: mileage is 0, keep new_price = base_price (no extra charge)
        return str(new_price)

    @http.route(['/online/subscription/without/fuel'], type='jsonrpc',
                auth="public",
                website=True)
    def get_without_fuel(self, **kwargs):
        """Calculate price for vehicle according to fuel type """
        try:
            vehicle_id = int(kwargs.get('vehicle') or 0)
        except (ValueError, TypeError):
            return '0.0'
        try:
            km = float(kwargs.get('extra_km') or 0.0)
        except (ValueError, TypeError):
            km = 0.0
        vehicle = request.env['fleet.vehicle'].sudo().browse(vehicle_id).exists()
        if not vehicle:
            return '0.0'
        ins = self._resolve_vehicle_insurance(vehicle)
        insurance_amount = ins.insurance_amount or 0.0
        base_price = (vehicle.duration * vehicle.subscription_price) + insurance_amount
        new_price = base_price
        if km > vehicle.free_km:
            new_price = base_price + (vehicle.charge_km * km)
        return str(new_price)

    @http.route('/online/subscription/cancel', auth='user', website=True)
    def cancellation_form(self):
        """Cancel subscription form through website"""
        customer_id = request.env.user.partner_id
        vehicle_id = request.env['fleet.subscription'].sudo().search(
            [('customer_id', '=', customer_id.id),
             ('state', '=', 'subscribed')])
        vals = {
            'customers': customer_id.name,
            'vehicles': vehicle_id,
        }
        return http.request.render(
            'vehicle_subscription.subscription_cancellation_form', vals)

    def _get_changeable_vehicles(self, partner):
        """Return subscribed vehicles for partner that have no open change request."""
        subscribed_vehicles = request.env['fleet.subscription'].sudo().search([
            ('state', '=', 'subscribed'),
            ('customer_id', '=', partner.id),
        ]).mapped('vehicle_id')
        open_vehicle_ids = request.env['subscription.request'].sudo().search([
            ('customer_id', '=', partner.id),
            ('state', '=', 'to_approve'),
        ]).mapped('current_vehicle_id').ids
        return subscribed_vehicles.filtered(lambda v: v.id not in open_vehicle_ids)

    @http.route('/online/choose/vehicle', type='jsonrpc', auth="user",
                website=True)
    def choose_vehicle(self, **kwargs):
        """Only display changeable subscribed vehicles of the logged-in customer"""
        partner = request.env.user.partner_id
        vehicle_ids = self._get_changeable_vehicles(partner)
        if not vehicle_ids:
            return []
        vehicle = [(rec.id, rec.name) for rec in vehicle_ids]
        return list(set(vehicle))

    @http.route('/online/cancellation/click', auth='user', type='http',
                website=True)
    def cancellation_click_form(self, **kwargs):
        """Proceed with cancellation button click"""
        customer_id = request.env.user.partner_id
        try:
            vehicle = int(kwargs.get('vehicle') or 0)
        except (ValueError, TypeError):
            vehicle = 0
        reason = kwargs.get('reason')
        subscription = request.env['fleet.subscription'].sudo().browse(vehicle).exists()
        if not subscription or subscription.customer_id != customer_id:
            return request.redirect('/online/subscription/cancel')
        vehicle_id = subscription.vehicle_id
        existing_request = request.env['cancellation.request'].sudo().search([
            ('customer_id', '=', customer_id.id),
            ('vehicle_id', '=', vehicle_id.id),
            ('state', 'in', ['draft', 'to_approve']),
        ], limit=1)
        if existing_request:
            values = {
                'customer': customer_id.name,
                'vehicle': vehicle_id.name,
                'existing_request': existing_request,
            }
            return request.render(
                'vehicle_subscription.existing_cancellation_popup', values)
        cancel_request = request.env['cancellation.request'].sudo().create({
            'customer_id': customer_id.id,
            'vehicle_id': vehicle_id.id,
            'reason': reason,
        })
        values = {
            'customer': customer_id.name,
            'vehicle': vehicle_id.name,
        }
        cancel_request.state = 'to_approve'
        return request.render('vehicle_subscription.booking_cancellation',
                              values)

    @http.route('/online/subscription/change', auth='user', website=True)
    def subscription_change_form(self):
        """Render the change-subscription form with eligible active vehicles."""
        customer_id = request.env.user.partner_id
        eligible_vehicles = self._get_changeable_vehicles(customer_id)
        if not eligible_vehicles:
            existing_request = request.env['subscription.request'].sudo().search([
                ('customer_id', '=', customer_id.id),
                ('state', '=', 'to_approve'),
            ], limit=1)
            if existing_request:
                values = {
                    'customer': customer_id.name,
                    'current_vehicle': existing_request.current_vehicle_id.name,
                    'existing_request': existing_request,
                }
                return request.render(
                    'vehicle_subscription.existing_subscription_popup', values)
        vals = {
            'vehicles': eligible_vehicles,
            'customers': customer_id.name,
        }
        return http.request.render(
            'vehicle_subscription.subscription_change_form', vals)

    @http.route('/online/subscription/change/vehicle', auth='user',
                type='http', website=True)
    def change_click_form(self, **kwargs):
        """ Rendered response based on the conditions:
         - If the 'vehicle' parameter is a subscribed vehicle of the customer
           and 'checkbox_model' is 'on', render
           'vehicle_subscription.subscription_change_button'.
         - Otherwise render
           'vehicle_subscription.subscription_change_boolean_false'."""
        customer_id = request.env.user.partner_id
        if kwargs.get('vehicle'):
            try:
                vehicle = int(kwargs.get('vehicle'))
            except (ValueError, TypeError):
                return request.redirect('/online/subscription/change')
            reason = kwargs.get('reason')
            checkbox = kwargs.get('checkbox_model')
            vehicle_id = request.env['fleet.vehicle'].sudo().browse(vehicle).exists()
            active_sub = request.env['fleet.subscription'].sudo().search([
                ('customer_id', '=', customer_id.id),
                ('vehicle_id', '=', vehicle_id.id),
                ('state', '=', 'subscribed'),
            ], limit=1) if vehicle_id else request.env['fleet.subscription']
            if not vehicle_id or not active_sub:
                return request.redirect('/online/subscription/change')
            new_vehicle_id = request.env['fleet.vehicle'].sudo() \
                .search([('model_id', '=', vehicle_id.model_id.id)])
            if checkbox == 'on':
                values = {
                    'customer_name': customer_id.name,
                    'vehicle_id': vehicle_id.id,
                    'vehicle_name': vehicle_id.name,
                    'vehicles': [rec for rec in new_vehicle_id],
                    'reason': reason,
                }
                return request.render(
                    'vehicle_subscription.subscription_change_button', values)
            else:
                return request.render(
                    'vehicle_subscription.subscription_change_boolean_false')
        else:
            return request.redirect('/online/subscription/change')

    @http.route('/online/subscription/change/button', auth='user',
                type='http', website=True)
    def click_form(self, **kwargs):
        """Rendered response for the
            'vehicle_subscription.change_subscription' template. """
        customer_id = request.env.user.partner_id
        reason = kwargs.get('reason')
        current_vehicle = kwargs.get('vehicle')
        try:
            current_vehicle_int = int(kwargs.get('vehicle_id') or 0)
        except (ValueError, TypeError):
            current_vehicle_int = 0
        try:
            vehicle_id = int(kwargs.get('new_vehicle') or 0)
        except (ValueError, TypeError):
            vehicle_id = 0
        if current_vehicle_int:
            current_vehicle_id = request.env['fleet.vehicle'].sudo().browse(
                current_vehicle_int).exists()
        else:
            current_vehicle_id = request.env['fleet.vehicle'].sudo() \
                .search([('name', '=', current_vehicle)], limit=1)
        active_sub = request.env['fleet.subscription'].sudo().search([
            ('customer_id', '=', customer_id.id),
            ('vehicle_id', '=', current_vehicle_id.id),
            ('state', '=', 'subscribed'),
        ], limit=1) if current_vehicle_id else request.env['fleet.subscription']
        open_req = request.env['subscription.request'].sudo().search([
            ('customer_id', '=', customer_id.id),
            ('current_vehicle_id', '=', current_vehicle_id.id),
            ('state', '=', 'to_approve'),
        ], limit=1) if current_vehicle_id else request.env['subscription.request']
        vehicle = request.env['fleet.vehicle'].sudo().browse(vehicle_id).exists()
        if (not current_vehicle_id or not active_sub or open_req
                or not vehicle or vehicle == current_vehicle_id or not reason):
            return request.redirect('/online/subscription/change')
        change_subscription = request.env['subscription.request'] \
            .sudo().create({
            'current_vehicle_id': current_vehicle_id.id,
            'new_vehicle_id': vehicle.id,
            'reason_to_change': reason,
            'customer_id': customer_id.id,
            'is_subscription': True,
        })
        change_subscription.is_subscription = True
        change_subscription.state = 'to_approve'
        return request.render('vehicle_subscription.change_subscription')

    @http.route('/online/proceed/cancellation', auth='user', type='http',
                website=True)
    def proceed_cancellation(self):
        """Proceed with cancellation in change subscription """
        return request.redirect('/online/subscription/cancel')

    @http.route(['/web/signup/user'], type='http', auth="user",
                website=True)
    def redirect_login(self):
        """Used to redirect on clicking signup page"""
        return request.redirect('/online/subscription')