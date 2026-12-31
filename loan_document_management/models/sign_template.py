# -*- coding: utf-8 -*-
from odoo import fields, models


class SignTemplate(models.Model):
    _inherit = 'sign.template'

    is_loan_template = fields.Boolean(string="Loan Template",
                                     help="Template used in Lease document "
                                          "management")
    is_quote_template = fields.Boolean(string="Quote Template",
                                      help="Template used in Lease document "
                                           "management")