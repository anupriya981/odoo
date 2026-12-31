from odoo import models, fields, api
from odoo.exceptions import UserError
import ast

class AccountAccount(models.Model):
    _inherit = 'account.account'

    balance_sheet_report = fields.Many2many(
        'account.report.line',
        'account_account_account_bs_report_line_rel',
        string='Acquipt Balance Sheet',
        domain="[('report_id.name', '=', 'Acquipt Balance Sheet')]"
    )
    trigger_balance_sheet_logic = fields.Many2many(
        'account.report.line',
        string='Acquipt Balance Sheet',
        compute='_compute_trigger_balance_sheet',
        store=False
    )
    previous_balance_sheet_report = fields.Many2many(
        'account.report.line',
        string='Previous Balance Sheet Report',
        compute='_compute_previous_balance_sheet_report',
        store=False
    )
    profit_and_loss_report = fields.Many2many(
        'account.report.line',
        'account_account_account_pl_report_line_rel',
        string='Acquipt P&L Report',
        domain="[('report_id.name', '=', 'Acquipt Profit and Loss')]"
    )
    trigger_profit_and_loss_report_logic = fields.Many2many(
        'account.report.line',
        string='Acquipt Profit and Loss',
        compute='_compute_trigger_profit_and_loss_report',
        store=False
    )
    previous_profit_and_loss_report = fields.Many2many(
        'account.report.line',
        string='Previous P&L Report',
        compute='_compute_previous_profit_and_loss_report',
        store=False
    )
    income_statement_report = fields.Many2many(
        'account.report.line',
        'account_account_account_isd_report_rel',
        string='Acquipt Income Statement',
        domain="[('report_id.name', '=', 'Income Statement Detail')]"
    )
    trigger_income_statement_report_logic = fields.Many2many(
        'account.report.line',
        string='Income Statement Detail',
        compute='_compute_trigger_income_statement_report',
        store=False
    )
    previous_income_statement_report = fields.Many2many(
        'account.report.line',
        string='Previous Income Statement Report',
        compute='_compute_previous_income_statement_report',
        store=False
    )

    @api.depends('code')
    def _compute_trigger_balance_sheet(self):
        for account in self:
            if not account.code:
                account.trigger_balance_sheet_logic = False
                continue
            expressions = self.env['account.report.expression'].search([
                ('formula', 'ilike', account.code),
            ])
            lines = self.env['account.report.line'].search([
                ('report_id.name', '=', 'Acquipt Balance Sheet'),
                ('expression_ids', 'in', expressions.ids),
            ])
            if not account.balance_sheet_report:
                account.balance_sheet_report = lines
            account.trigger_balance_sheet_logic = lines or False

    @api.depends('code')
    def _compute_trigger_profit_and_loss_report(self):
        for account in self:
            if not account.code:
                account.trigger_profit_and_loss_report_logic = False
                continue
            expressions = self.env['account.report.expression'].search([
                ('formula', 'ilike', account.code),
            ])
            lines = self.env['account.report.line'].search([
                ('report_id.name', '=', 'Acquipt Profit and Loss'),
                ('expression_ids', 'in', expressions.ids),
            ])
            if not account.profit_and_loss_report:
                account.profit_and_loss_report = lines
            account.trigger_profit_and_loss_report_logic = lines or False

    @api.depends('code')
    def _compute_trigger_income_statement_report(self):
        for account in self:
            if not account.code:
                account.trigger_income_statement_report_logic = False
                continue
            expressions = self.env['account.report.expression'].search([
                ('formula', 'ilike', account.code),
            ])
            lines = self.env['account.report.line'].search([
                ('report_id.name', '=', 'Income Statement Detail'),
                ('expression_ids', 'in', expressions.ids),
            ])
            if not account.income_statement_report:
                account.income_statement_report = lines
            account.trigger_income_statement_report_logic = lines or False

    @api.depends('code')
    def _compute_previous_profit_and_loss_report(self):
        for account in self:
            expressions = self.env['account.report.expression'].search([
                ('formula', 'ilike', account.code),
            ])
            lines = self.env['account.report.line'].search([
                ('report_id.name', '=', 'Acquipt Profit and Loss'),
                ('expression_ids', 'in', expressions.ids),
            ])
            account.previous_profit_and_loss_report = lines

    @api.depends('code')
    def _compute_previous_balance_sheet_report(self):
        for account in self:
            expressions = self.env['account.report.expression'].search([
                ('formula', 'ilike', account.code),
            ])
            lines = self.env['account.report.line'].search([
                ('report_id.name', '=', 'Acquipt Balance Sheet'),
                ('expression_ids', 'in', expressions.ids),
            ])
            account.previous_balance_sheet_report = lines

    @api.depends('code')
    def _compute_previous_income_statement_report(self):
        for account in self:
            expressions = self.env['account.report.expression'].search([
                ('formula', 'ilike', account.code),
            ])
            lines = self.env['account.report.line'].search([
                ('report_id.name', '=', 'Income Statement Detail'),
                ('expression_ids', 'in', expressions.ids),
            ])
            account.previous_income_statement_report = lines

    @api.onchange('balance_sheet_report')
    def _onchange_balance_sheet_report_fields(self):
        self._update_account_expression_on_onchange(
            report_field_name='balance_sheet_report',
            previous_field_name='previous_balance_sheet_report',
            report_name='Acquipt Balance Sheet'
        )

    @api.onchange('profit_and_loss_report')
    def _onchange_profit_and_loss_report_fields(self):
        self._update_account_expression_on_onchange(
            report_field_name='profit_and_loss_report',
            previous_field_name='previous_profit_and_loss_report',
            report_name='Acquipt Profit and Loss'
        )

    @api.onchange('income_statement_report')
    def _onchange_income_statement_report_fields(self):
        self._update_account_expression_on_onchange(
            report_field_name='income_statement_report',
            previous_field_name='previous_income_statement_report',
            report_name='Income Statement Detail'
        )

    def _update_account_expression_on_onchange(self, report_field_name, previous_field_name, report_name):
        Expression = self.env['account.report.expression']

        for account in self:
            current_lines = getattr(account, report_field_name).filtered(
                lambda l: l.report_id.name == report_name
            )
            previous_lines = getattr(account, previous_field_name)

            added_lines = current_lines - previous_lines
            removed_lines = previous_lines - current_lines

            for line in added_lines._origin:
                expression = Expression.search([
                    ('report_line_id', '=', line.id),
                    ('engine', '=', 'domain'),
                ], limit=1)
                existing_codes = []
                if expression:
                    existing_codes = account._extract_account_codes_from_expression(expression.formula)

                if account.code not in existing_codes:
                    updated_codes = sorted(set(existing_codes + [account.code]))
                    domain_expr = [('account_id.code', 'in', updated_codes)]
                    if expression:
                        expression.write({'formula': domain_expr})
                    else:
                        raise UserError(f"No expression found for line '{line.name}'. Please add an expression line.")

            for line in removed_lines._origin:
                expression = Expression.search([
                    ('report_line_id', '=', line.id),
                    ('engine', '=', 'domain'),
                ], limit=1)

                if expression:
                    codes = account._extract_account_codes_from_expression(expression.formula)
                    if account.code in codes:
                        updated_codes = list(set(codes) - {account.code})
                        if updated_codes:
                            expression.write({'formula': [('account_id.code', 'in', updated_codes)]})
                        else:
                            expression.unlink()

    def _extract_account_codes_from_expression(self, formula):
        if isinstance(formula, str):
            try:
                formula = ast.literal_eval(formula)
            except Exception:
                return []

        if not isinstance(formula, list):
            return []

        codes = []
        for cond in formula:
            if isinstance(cond, (list, tuple)) and cond[0] == 'account_id.code':
                if cond[1] == '=':
                    codes.append(cond[2])
                elif cond[1] == 'in':
                    codes.extend(cond[2])
            elif isinstance(cond, list):
                codes.extend(self._extract_account_codes_from_expression(cond))
        return codes



        # for account in self:
        #     account_code = account.code.strip()  # Make sure code is clean
        #     account._compute_balance_sheet_report()  # Ensure the computed field is available
        #
        #     for report_line in account.balance_sheet_report:
        #         formula = (report_line.account_codes_formula or "").replace(" ", "")
        #         codes = formula.split(',') if formula else []
        #
        #         if account_code not in codes:
        #             codes.append(account_code)
        #             # Re-join codes into formula
        #             new_formula = ', '.join(codes)
        #             report_line.account_codes_formula = new_formula
        #             # Optional debug
        #             print(f"Added {account_code} to report line {report_line.name}")
        # return True

# from odoo import api,models, fields
#
# class AccountAccount(models.Model):
#     _inherit = 'account.account'
#
#
#     balance_sheet_report = fields.Many2many(
#             'account.report.line',
#             string='Balance Sheet Lines',
#             compute='_compute_balance_sheet_report',
#             store=False,
#             domain="[('report_id.name', '=', 'Acquipt Balance Sheet')]"
#         )
#
#     @api.depends()
#     def _compute_balance_sheet_report(self):
#             for account in self:
#                 # Search report lines linked to this account & the specific report
#                 lines = self.env['account.report.line'].search([
#                     ('report_id.name', '=', 'Acquipt Balance Sheet'),
#                     ('account_codes_formula', '=', account.code)
#                 ])
#                 account.balance_sheet_report = lines
