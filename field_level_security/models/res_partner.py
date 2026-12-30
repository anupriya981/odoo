# -*- coding: utf-8 -*-
from odoo import models, fields, api

class ResPartner(models.Model):
    _inherit = 'res.partner'

    credit_limit = fields.Float(
        string='Credit Limit',
    )
    bank_account_id = fields.Many2one(
        'res.partner.bank',
        string='Bank Account',
    )
    vat = fields.Char(
        string='Tax ID',
    )
    employee_salary = fields.Float(
        string='Employee Salary',
    )

