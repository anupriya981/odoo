# -*- coding: utf-8 -*-
from odoo import models, fields, api, _

class AccountPayment(models.Model):
    _inherit = "account.payment"

    def _get_aml_default_display_name_list(self):
        self.ensure_one()
        if self.payment_method_code == 'check_printing' or (self.payment_method_line_id and self.payment_method_line_id.code == 'check_printing'):
            val = self.check_number or self.memo or ''
            return [
                ('label', _("Checks")),
                ('sep', ': '),
                ('check_number', val),
            ]
        return super()._get_aml_default_display_name_list()

    def write(self, vals):
        res = super().write(vals)
        if 'check_number' in vals:
            for payment in self:
                if payment.move_id:
                    line_name = ''.join(x[1] for x in payment._get_aml_default_display_name_list() if x[1])
                    if line_name:
                        payment.move_id.line_ids.write({'name': line_name})
        return res

    def _check_build_page_info(self, i, p):
        page = super()._check_build_page_info(i, p)
        if 'phone' in page and self.company_id.id == 55:
            page['phone'] = False
        return page
