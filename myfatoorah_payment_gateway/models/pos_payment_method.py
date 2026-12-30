import logging
import re

import requests

from odoo import api, fields, models
from odoo.exceptions import AccessDenied, UserError
from odoo.tools import BinaryBytes, file_open

_logger = logging.getLogger(__name__)

API_URLS = {
    'default': 'https://api.myfatoorah.com',
    'ae': 'https://api-ae.myfatoorah.com',
    'sa': 'https://api-sa.myfatoorah.com',
    'qa': 'https://api-qa.myfatoorah.com',
    'eg': 'https://api-eg.myfatoorah.com',
}
TEST_URL = 'https://apitest.myfatoorah.com'


class PosPaymentMethod(models.Model):
    _inherit = 'pos.payment.method'

    myfatoorah_token = fields.Char(
        'MyFatoorah API Key', copy=False, groups='point_of_sale.group_pos_manager')
    myfatoorah_country = fields.Selection(
        [('default', 'Kuwait / Bahrain / Jordan / Oman'), ('ae', 'UAE'),
         ('sa', 'Saudi Arabia'), ('qa', 'Qatar'), ('eg', 'Egypt')],
        string='MyFatoorah Country', default='default')
    myfatoorah_test_mode = fields.Boolean('MyFatoorah Test Mode', default=True)

    def _get_external_qr_provider_selection(self):
        return super()._get_external_qr_provider_selection() + [('myfatoorah', 'MyFatoorah')]

    @api.depends('payment_provider', 'custom_image')
    def _compute_image(self):
        super()._compute_image()
        for method in self:
            if method.payment_provider == 'myfatoorah' and not method.custom_image:
                with file_open('myfatoorah_payment_gateway/static/description/icon.png', 'rb') as image:
                    method.image = BinaryBytes(image.read())

    def _myfatoorah_request(self, endpoint, payload):
        self.ensure_one()
        if not (self.env.su or self.env.user.has_group('point_of_sale.group_pos_user')):
            raise AccessDenied()
        method = self.sudo()
        if method.payment_provider != 'myfatoorah' or not method.myfatoorah_token:
            raise UserError(self.env._('MyFatoorah is not configured on this payment method.'))
        url = TEST_URL if method.myfatoorah_test_mode else API_URLS[method.myfatoorah_country or 'default']
        try:
            response = requests.post(
                f'{url}/v2/{endpoint}', json=payload, timeout=15,
                headers={'Authorization': f'Bearer {method.myfatoorah_token}'})
            data = response.json()
        except (requests.exceptions.RequestException, ValueError) as error:
            _logger.warning('MyFatoorah %s failed: %s', endpoint, error)
            raise UserError(self.env._('Could not get a valid answer from MyFatoorah.')) from error
        if not data.get('IsSuccess'):
            errors = data.get('ValidationErrors') or []
            message = (errors[0].get('Error') if errors else data.get('Message')) or response.status_code
            _logger.warning('MyFatoorah %s rejected: %s', endpoint, data)
            raise UserError(self.env._('MyFatoorah: %s', message))
        return data.get('Data') or {}

    def _myfatoorah_mobile(self, partner):
        """Split the customer phone into MyFatoorah's country code and number."""
        phone = (partner.phone or '').strip()
        if not phone:
            raise UserError(self.env._('Select a customer with a mobile number to send the SMS.'))
        digits = re.sub(r'[^0-9]', '', phone)
        if phone.startswith(('+', '00')):
            # The number carries its own code, as saved by the quick customer popup
            if phone.startswith('00'):
                digits = digits[2:]
            codes = set(self.env['res.country'].sudo().search([]).mapped('phone_code'))
            code = next((digits[:size] for size in (1, 2, 3)
                         if digits[:size] and int(digits[:size]) in codes), None)
            if not code:
                raise UserError(self.env._('Unknown country code in the mobile number: %s', phone))
            digits = digits[len(code):]
        else:
            code = str((partner.country_id or self.company_id.country_id).phone_code or '')
            if not code:
                raise UserError(self.env._('Add the country code to the mobile number.'))
            if digits.startswith(code) and len(digits) >= len(code) + 8:
                digits = digits[len(code):]
            digits = digits.lstrip('0')
        if not 3 <= len(digits) <= 11:
            raise UserError(self.env._('The customer mobile number is not valid: %s', phone))
        return f'+{code}', digits

    def myfatoorah_create_invoice(self, data):
        """Create an invoice, have MyFatoorah SMS it and return its link."""
        self.ensure_one()
        partner = self.env['res.partner'].browse(data.get('partner_id')).exists()
        country_code, mobile = self._myfatoorah_mobile(partner)
        result = self._myfatoorah_request('SendPayment', {
            'NotificationOption': 'SMS',
            'MobileCountryCode': country_code,
            'CustomerMobile': mobile,
            'CustomerName': partner.name or 'POS Customer',
            'InvoiceValue': data['amount'],
            'DisplayCurrencyIso': data['currency'],
            'CustomerReference': data['uuid'],
        })
        if not result.get('InvoiceId'):
            raise UserError(self.env._('MyFatoorah did not create the invoice.'))
        return {'invoice_id': str(result['InvoiceId']), 'invoice_url': result.get('InvoiceURL') or False}

    def myfatoorah_get_status(self, invoice_id, uuid):
        result = self._myfatoorah_request('GetPaymentStatus', {'Key': str(invoice_id), 'KeyType': 'InvoiceId'})
        if result.get('CustomerReference') != uuid:
            raise UserError(self.env._('This MyFatoorah invoice belongs to another payment.'))
        transactions = result.get('InvoiceTransactions') or []
        paid = [t for t in transactions if t.get('TransactionStatus') == 'Succss']
        last = (paid or transactions or [{}])[-1]
        return {
            'status': result.get('InvoiceStatus'),
            'attempt_status': last.get('TransactionStatus') or False,
            'error': last.get('Error') or False,
            'transaction_id': str(last.get('PaymentId') or invoice_id),
        }

    @api.model
    def _myfatoorah_setup(self):
        """Make MyFatoorah visible on the payment screen of each company's POS."""
        configs_by_company = self.env['pos.config'].sudo().search([]).grouped('company_id')
        for company, configs in configs_by_company.items():
            method = self.sudo().search(
                [('payment_provider', '=', 'myfatoorah'), ('company_id', '=', company.id)], limit=1)
            if method:
                if not method.config_ids:
                    method.config_ids = configs
                continue
            journal = self.env['account.journal'].sudo().search(
                [('type', '=', 'bank'), ('company_id', '=', company.id)], limit=1)
            if not journal:
                _logger.warning('MyFatoorah: no bank journal for company %s', company.name)
                continue
            self.sudo().with_company(company).create({
                'name': 'MyFatoorah Payment',
                'type': 'bank',
                'journal_id': journal.id,
                'company_id': company.id,
                'payment_method_type': 'external_qr',
                'payment_provider': 'myfatoorah',
                'config_ids': configs.ids,
            })
