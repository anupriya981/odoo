# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import UserError
from datetime import datetime, timedelta


class DevLoanLoan(models.Model):
    _inherit = 'dev.loan.loan'

    name = fields.Char(string='Name')
    loan_template_id = fields.Many2one('sign.template')
    sign_request_id = fields.Many2one('sign.request', string="Sign Request", readonly=True)
    total_advance = fields.Monetary(string='Total Advance', compute='_compute_total_advance', store=True)
    due_on_date = fields.Integer(string='Due on Date', compute='_compute_due_on_date', store=True)
    is_monthly = fields.Boolean(string='Is Monthly', default=True)
    borrower_address_demo = fields.Char('Borrower Address', compute='_compute_borrower_address')
    borrower_address = fields.Char('Borrower Address')
    today_date = fields.Date(string="Today's Date")
    date_required = fields.Date(string="Date Required")
    salesperson_id = fields.Many2one('res.users', string='Salesperson', readonly=True)
    salesperson_name = fields.Char(string='Salesperson Name', readonly=True)

    contact_name = fields.Char(string='Contact Name', readonly=True)
    opportunity_name = fields.Char(string='Opportunity Name', readonly=True)

    partner_id = fields.Many2one('res.partner',related='client_id')


    @api.depends('total_upfront_payments', 'emi_estimate', 'total_down_payment')
    def _compute_total_advance(self):
        for record in self:
            record.total_advance = (record.total_upfront_payments * record.emi_estimate) + record.total_down_payment

    @api.depends('installment_start_date')
    def _compute_due_on_date(self):
        for rec in self:
            if rec.installment_start_date:
                rec.due_on_date = rec.installment_start_date.day
            else:
                rec.due_on_date = 0

    # @api.depends('client_id')
    def _compute_borrower_address(self):
        # for record in self:
        #     record.borrower_address = record.client_id.contact_address or ''
        for record in self:
            if record.client_id:
                # Street part (can include street2 if exists)
                street_line = " ".join(filter(None, [
                    record.client_id.street,
                    record.client_id.street2
                ]))

                # City + State + Zip
                city_state_zip = " ".join(filter(None, [
                    record.client_id.city,
                    record.client_id.state_id.code,
                    record.client_id.zip
                ]))

                # Country
                country = record.client_id.country_id.name or ""

                # Combine with proper commas/spaces
                if street_line:
                    record.borrower_address = f"{street_line}, {city_state_zip} {country}".strip()
                else:
                    record.borrower_address = f"{city_state_zip} {country}".strip()
            else:
                record.borrower_address = ''
            record.borrower_address_demo = record.borrower_address

    # def action_send_quote_signature(self):
    #     """
    #     Directly update fields without relying on compute methods
    #     """
    #     for record in self:
    #         if not record.loan_template_id:
    #             raise UserError(_("Please select a document template before sending for signature."))
    #
    #         today = fields.Date.today()
    #         date_required = today + timedelta(days=7)
    #
    #         salesperson_id = False
    #         salesperson_name = False
    #         if record.lead_id and record.lead_id.user_id:
    #             salesperson_id = record.lead_id.user_id.id
    #             salesperson_name = record.lead_id.user_id.name
    #
    #         contact_name = False
    #         opportunity_name = False
    #         if record.lead_id:
    #             contact_name = record.lead_id.partner_id.name if record.lead_id.partner_id else False
    #             opportunity_name = record.lead_id.name
    #
    #         record.write({
    #             'today_date': today,
    #             'date_required': date_required,
    #             'salesperson_id': salesperson_id,
    #             'salesperson_name': salesperson_name,
    #             'contact_name': contact_name,
    #             'opportunity_name': opportunity_name,
    #         })
    #
    #         # Create sign request from template
    #         sign_request = self.env['sign.request'].create({
    #             'template_id': record.loan_template_id.id,
    #             'reference': record.name or 'Loan Quote',
    #             'request_item_ids': [
    #                 (0, 0, {
    #                     'partner_id': self.client_id.id,
    #                     'role_id': self.env.ref('sign.sign_item_role_customer').id,
    #                 })
    #             ],
    #         })
    #
    #         record.sign_request_id = sign_request.id
    #
    #         return {
    #             'type': 'ir.actions.act_window',
    #             'res_model': 'sign.request',
    #             'res_id': sign_request.id,
    #             'view_mode': 'form',
    #             'target': 'current',
    #         }

    def action_send_quote_signature(self):
        """
        Create a single sign.request with all required roles from the template
        """
        for record in self:
            if not record.loan_template_id:
                raise UserError(_("Please select a document template before sending for signature."))

            today = fields.Date.today()
            date_required = today + timedelta(days=7)

            salesperson_id = record.lead_id.user_id.id if record.lead_id and record.lead_id.user_id else False
            salesperson_name = record.lead_id.user_id.name if record.lead_id and record.lead_id.user_id else False

            contact_name = record.lead_id.partner_id.name if record.lead_id and record.lead_id.partner_id else False
            opportunity_name = record.lead_id.name if record.lead_id else False

            record.write({
                'today_date': today,
                'date_required': date_required,
                'salesperson_id': salesperson_id,
                'salesperson_name': salesperson_name,
                'contact_name': contact_name,
                'opportunity_name': opportunity_name,
            })

            # Prepare request items for all roles in template
            request_items = []
            for role in record.loan_template_id.sign_item_ids.mapped('responsible_id').sorted(lambda r: r.name):
                print('role',role)
                request_items.append((0, 0, {
                    # For now assigning current user as signer — adjust as needed
                    # 'partner_id': self.env.user.partner_id.id,
                    'partner_id': self.client_id.id,
                    'role_id': role.id,
                }))

            # Create one sign request containing all roles
            sign_request = self.env['sign.request'].create({
                'template_id': record.loan_template_id.id,
                'reference': record.name or 'Loan Quote',
                'request_item_ids': request_items,
            })

            record.sign_request_id = sign_request.id

            return {
                'type': 'ir.actions.act_window',
                'res_model': 'sign.request',
                'res_id': sign_request.id,
                'view_mode': 'form',
                'target': 'current',
            }

    def action_send_signature(self):
        for record in self:
            if not record.loan_template_id:
                raise UserError(_("Please select a document template before sending for signature."))

            # Prepare request items for all roles in template
            request_items = []
            for role in record.loan_template_id.sign_item_ids.mapped('responsible_id').sorted(lambda r: r.name):
                request_items.append((0, 0, {
                    # For now assigning current user as signer — adjust as needed
                    # 'partner_id': self.env.user.partner_id.id,
                    'partner_id': self.client_id.id,
                    'role_id': role.id,
                }))

            # Create sign request from template
            sign_request = self.env['sign.request'].create({
                'template_id': record.loan_template_id.id,
                'reference': record.name or 'Loan Document',
                'request_item_ids': request_items,
            })
            sign_request.request_item_ids.update({
                'record_model_id': self.env['ir.model']._get(self._name).id,
                'record_id': str(self.id), })

            record.sign_request_id = sign_request.id
            return {
                'type': 'ir.actions.act_window',
                'res_model': 'sign.request',
                'res_id': sign_request.id,
                'view_mode': 'form',
                'target': 'current',
            }