# -*- coding: utf-8 -*-
from odoo import models, fields, api,tools


class CheckRegisterLine(models.Model):
    _name = 'check.register.report'
    _description = 'Check Register Report Line'
    _auto = False

    chart_of_account = fields.Char(string='Chart of Account', readonly=True)
    date = fields.Date(string='Date', readonly=True)
    company_id = fields.Many2one('res.company', string='Company', readonly=True)
    journal_id = fields.Many2one('account.journal', string='Journal', readonly=True)
    journal_entry = fields.Char(string='Journal Entry', readonly=True)
    payment_date = fields.Date(string='Payment Date', readonly=True)
    label = fields.Char(string='Label', readonly=True)
    payment = fields.Char(string='Payment', readonly=True)
    partner_id = fields.Many2one('res.partner', string='Partner', readonly=True)
    reference = fields.Char(string='Reference', readonly=True)
    debit = fields.Float(string='Debit', readonly=True)
    credit = fields.Float(string='Credit', readonly=True)
    balance = fields.Float(string='Balance', readonly=True)

def init(self):
        # Drop existing view and recreate — runs on module install/upgrade
        tools.drop_view_if_exists(self._cr, self._table)
        self._cr.execute("""
            CREATE OR REPLACE VIEW check_register_report AS (
                SELECT
                    aml.id                          AS id,
                    aa.name->>'en_US'               AS chart_of_account,
                    aml.date                        AS date,
                    aml.company_id                  AS company_id,
                    aml.journal_id                  AS journal_id,
                    am.name                         AS journal_entry,
                    ap.date                         AS payment_date,
                    aml.name                        AS label,
                    ap.name                         AS payment,
                    aml.partner_id                  AS partner_id,
                    aml.ref                         AS reference,
                    aml.debit                       AS debit,
                    aml.credit                      AS credit,
                    (aml.debit - aml.credit)        AS balance

                FROM account_move_line aml
                JOIN account_move am
                    ON aml.move_id = am.id
                JOIN res_company rc
                    ON aml.company_id = rc.id
                JOIN account_account aa
                    ON aml.account_id = aa.id
                JOIN account_payment ap
                    ON am.id = ap.move_id
                JOIN account_journal aj
                    ON aml.journal_id = aj.id
                LEFT JOIN res_partner rp
                    ON aml.partner_id = rp.id
                LEFT JOIN account_payment_method apm
                    ON ap.payment_method_id = apm.id

                WHERE apm.name->>'en_US' = 'Checks'
                  AND aj.type ILIKE 'bank'
                  AND aa.name->>'en_US' ILIKE '%Accounts Payable%'
                  AND aa.code_store::text LIKE '%"2000000"%'
                  AND aml.parent_state = 'posted'
            )
        """)