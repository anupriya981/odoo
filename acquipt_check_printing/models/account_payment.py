# -*- coding: utf-8 -*-
from odoo import models, fields, _
import base64
from odoo.exceptions import UserError, ValidationError, RedirectWarning
from odoo.exceptions import ValidationError


class AccountPayment(models.Model):
    _inherit = 'account.payment'

    def _check_build_page_info(self, i, p):
        # EXTENDS 'account_check_printing'
        page = super()._check_build_page_info(i, p)
        account = self.journal_id.default_account_id
        bank = self.journal_id.bank_id
        bank_account = self.journal_id.bank_account_id
        total_net_paid = sum(self.reconciled_bill_ids.mapped('amount_total'))

        bill_lines = []
        no_of_bill = len(self.reconciled_bill_ids)
        for bill in self.reconciled_bill_ids:
            price_without_discount = sum(bill.invoice_line_ids.mapped('price_unit')) + bill.amount_tax
            net_paid = bill.amount_total
            total_discount = price_without_discount - net_paid
            bill_lines.append({
                'date': bill.invoice_date.strftime('%m/%d/%Y') if bill.invoice_date else '',
                'vendor_invoice': bill.name or '',
                'vendor_invoice_comments': bill.ref or '',
                'total_invoice': "{:.2f}".format(price_without_discount),
                'total_discount': "{:.2f}".format(total_discount),
                'net_paid': "{:.2f}".format(net_paid),
                'memo': self.memo,
            })

        page.update({
            'is_include_memo': self.is_include_memo,
            'no_of_bill': no_of_bill,
            'phone': self.company_id.phone or '',
            'payment_ref': self.name or '',
            'bic': bank.bic or '',
            'routing_no': bank_account.clearing_number,
            'bank_signature': account.signature if account and account.signature else False,
            'micr_account_number': bank_account.acc_number if bank_account.acc_number else '',
            'bill_lines': bill_lines,
            'total_net_paid': "{:.2f}".format(total_net_paid),
            'manual_sequence': self.journal_id.check_next_number if self.journal_id.check_manual_sequencing else 0,
            'memo': self.memo if not self.reconciled_bill_ids else '',
            'street_1': self.partner_id.street,
            'street_2': self.partner_id.street2,
        })

        return page

    def unmark_as_sent(self):
        """To unlink attachment on each time of un-marking as sent"""
        self.write({'is_sent': False})
        self.attachment_ids.unlink()
