from odoo import fields, models
from odoo.exceptions import ValidationError


class HrSalaryRule(models.Model):
    _inherit = 'hr.salary.rule'

    debit_account_id = fields.Many2one('account.account',
                                       string="Debit Account")
    credit_account_id = fields.Many2one('account.account',
                                        string="Credit Account")


class HrPayslip(models.Model):
    _inherit = 'hr.payslip'

    journal_entry_id = fields.Many2one('account.move', readonly=1)

    def action_payslip_done(self):
        res = super().action_payslip_done()
        merged_data = {}

        for rec in self.line_ids:
            if rec.total > 0:
                account_id = rec.salary_rule_id.debit_account_id.id
                if account_id:
                    merged_data.setdefault(account_id,
                                           {'account_id': account_id,
                                            'debit': 0.0, 'credit': 0.0})
                    merged_data[account_id]['debit'] += rec.amount

                account_id = rec.salary_rule_id.credit_account_id.id
                if account_id:
                    merged_data.setdefault(account_id,
                                           {'account_id': account_id,
                                            'debit': 0.0, 'credit': 0.0})
                    merged_data[account_id]['credit'] += rec.amount

        merged_list = [(0, 0, data) for data in merged_data.values()]

        if not merged_list:
            raise ValidationError(
                "Please configure accounts in the salary rule properly.")

        entry_id = self.env['account.move'].create({
            'move_type': 'entry',
            'ref': self.number,
            'date': fields.Date.today(),
            'line_ids': merged_list
        })
        self.write({
            'journal_entry_id': entry_id.id
        })

        return res


class HrPayslipRun(models.Model):
    _inherit = 'hr.payslip.run'

    state = fields.Selection([
        ('draft', 'Draft'),
        ('to_confirm', 'To Confirm'),
        ('done', 'Done'),
        ('cancel', 'Canceled')
    ], string='Status', index=True, readonly=True, copy=False, default='draft')

    journal_entry_id = fields.Many2one('account.move', readonly=1)

    def action_confirm(self):
        payslip_ids = self.slip_ids.mapped('line_ids')
        merged_data = {}
        for rec in payslip_ids:
            if rec.total > 0:
                account_id = rec.salary_rule_id.debit_account_id.id
                if account_id:
                    merged_data.setdefault(account_id,
                                           {'account_id': account_id,
                                            'debit': 0.0, 'credit': 0.0})
                    merged_data[account_id]['debit'] += rec.amount

                account_id = rec.salary_rule_id.credit_account_id.id
                if account_id:
                    merged_data.setdefault(account_id,
                                           {'account_id': account_id,
                                            'debit': 0.0, 'credit': 0.0})
                    merged_data[account_id]['credit'] += rec.amount
        merged_list = [(0, 0, data) for data in merged_data.values()]
        if merged_list:
            entry_id = self.env['account.move'].create({
                'move_type': 'entry',
                'ref': self.name,
                'date': fields.Date.today(),
                'line_ids': merged_list
            })
            self.slip_ids.write({'state': 'done'})
            self.write({'state': 'done',
                        'journal_entry_id': entry_id.id})
        else:
            raise ValidationError(
                "Please configure accounts in the salary rule properly.")


class HrPayslipEmployees(models.TransientModel):
    _inherit = 'hr.payslip.employees'

    def compute_sheet(self):
        res = super().compute_sheet()
        active_id = self.env.context.get('active_id')
        self.env['hr.payslip.run'].browse(active_id).write(
            {'state': 'to_confirm'})
        return res
