from datetime import datetime, timedelta

from dateutil import relativedelta
from odoo import api, fields, models
from odoo.tools import html2plaintext


class DevLoanLoan(models.Model):
    _inherit = 'dev.loan.loan'

    def fetch_leasing_lookup_data(self, data):
        if data.get('partner'):
            partner_id = self.env['res.partner'].search_read(
                [('id', '=', data['partner'])],
                ['name', 'city', 'state_id', 'zip', 'phone', 'email',
                 'mobile'], )
            leases_data = []
            lease_total_amount = 0
            leases = self.env['dev.loan.loan'].search([('client_id','=',data['partner']),('state','=','approve')])
            for lease in leases:
                lease_total_amount = lease_total_amount + lease.loan_amount
                leas_start_data = lease.request_date + relativedelta.relativedelta(
                    months=1)
                leas_end_data = leas_start_data + relativedelta.relativedelta(
                    months=lease.loan_term)
                lease_values = {}
                lease_values['id'] = lease.id
                lease_values['name'] = lease.name
                lease_values['amount'] = round(lease.loan_amount,2)
                lease_values['start_date'] = leas_start_data
                lease_values['lease_end_data'] = leas_end_data
                lease_values['description'] = lease.loan_description
                lease_values['industry'] = lease.industry_id.name
                leases_data.append(lease_values)
            payments_made = self.env['dev.loan.installment'].search_count(
                [('state', '=', 'paid'),('client_id','=',data['partner'])])
            remaining_payments = self.env['dev.loan.installment'].search_count(
                [('state', '=', 'unpaid'),('client_id','=',data['partner'])])
            total_payments = self.env['dev.loan.installment'].search_count([('client_id','=',data['partner'])])
            unpaid_installments = self.env['dev.loan.installment'].search(
                [('state', '=', 'unpaid'),('client_id','=',data['partner'])])
            unpaid_total = sum(unpaid_installments.mapped('total_amount'))
            unpaid_total = round(unpaid_total,2)
            total_installments = self.env['dev.loan.installment'].search([('client_id','=',data['partner'])])
            total_installment_amount = sum(
                total_installments.mapped('total_amount'))
            total_installment_amount = round(total_installment_amount,2)
            notes = self.env['res.partner'].search_read(
                [('id','=',data['partner'])],
                ['name', 'comment'], )
            for note in notes:
                note['comment'] = html2plaintext(note['comment'])
            payment_history_content = []
            if data.get('lease'):
                payment_history = self.env['dev.loan.installment'].search([('loan_id','=',data.get('lease'))])
                installments = payment_history.mapped('move_id')
                for payment in installments:
                    history_content = {}
                    history_content['id'] = payment.id,
                    history_content['invoice'] = payment.name,
                    history_content['invoice_date'] = payment.invoice_date,
                    history_content['deposit_date'] = payment.invoice_date,
                    history_content['amount_applied'] = round(payment.amount_total,2),
                    history_content['invoice_balance'] = round(payment.amount_residual,2),
                    payment_history_content.append(history_content)
                total_amount_applied = sum(installments.mapped('amount_total'))
                total_invoice_balance = sum(installments.mapped('amount_residual'))

                payment_history_detail = []
                cash_amount_applied_total = 0
                invoice_balance_total = 0
                for installment in installments:
                    payments = installment.mapped('matched_payment_ids')
                    payments = sorted(payments,key=lambda p: p.id)
                    installment_total = installment.amount_total
                    if payments:
                        for payment in payments:
                            installment_total = installment_total - payment.amount
                            payment_data = {}
                            invoice_balance = round(installment_total,2)
                            payment_data['id'] = payment.id
                            payment_data['invoice'] = installment.name
                            payment_data['check_no'] = payment.name
                            payment_data['deposit_date'] = payment.date
                            payment_data['date_created'] = payment.move_id.date
                            payment_data['cash_amount_applied'] = round(payment.amount,2)
                            payment_data['invoice_balance'] = round(invoice_balance,2)
                            payment_history_detail.append(payment_data)
                            cash_amount_applied_total = cash_amount_applied_total + payment.amount
                            invoice_balance_total = invoice_balance_total + invoice_balance
            else:
                payment_history = self.env['dev.loan.installment'].search(
                    [('client_id','=',data['partner'])])
                installments = payment_history.mapped('move_id')
                for payment in installments:
                    history_content = {}
                    history_content['id'] = payment.id,
                    history_content['invoice'] = payment.name,
                    history_content['invoice_date'] = payment.invoice_date,
                    history_content['deposit_date'] = payment.invoice_date,
                    history_content['amount_applied'] = payment.amount_total,
                    history_content['invoice_balance'] = payment.amount_residual,
                    payment_history_content.append(history_content)
                total_amount_applied = sum(installments.mapped('amount_total'))
                total_invoice_balance = sum(installments.mapped('amount_residual'))

                payment_history_detail = []
                cash_amount_applied_total = 0
                invoice_balance_total = 0
                for installment in installments:
                    payments = installment.mapped('matched_payment_ids')
                    payments = sorted(payments,key=lambda p: p.id)
                    installment_total = installment.amount_total
                    if payments:
                        for payment in payments:
                            installment_total = installment_total - payment.amount
                            payment_data = {}
                            invoice_balance = round(installment_total,2)
                            payment_data['id'] = payment.id
                            payment_data['invoice'] = installment.name
                            payment_data['check_no'] = payment.name
                            payment_data['deposit_date'] = payment.date
                            payment_data['date_created'] = payment.move_id.date
                            payment_data['cash_amount_applied'] = payment.amount
                            payment_data['invoice_balance'] = invoice_balance
                            payment_history_detail.append(payment_data)
                            cash_amount_applied_total = cash_amount_applied_total + payment.amount
                            invoice_balance_total = invoice_balance_total + invoice_balance
            return {"partners": partner_id, "leases": leases_data,
                    "lease_total_amount": round(lease_total_amount,2),
                    "payments_made": payments_made,
                    "remaining_payments": remaining_payments,
                    "total_payments": total_payments,
                    "unpaid_total": unpaid_total,
                    "total_installment_amount": total_installment_amount,
                    "notes": notes,
                    "payment_history_content": payment_history_content,
                    "total_amount_applied": total_amount_applied,
                    "total_invoice_balance":total_invoice_balance,
                    "payment_history_detail":payment_history_detail,
                    "cash_amount_applied_total":round(cash_amount_applied_total,2),
                    "invoice_balance_total":round(invoice_balance_total,2),
                    }
        else:
            partners = self.env['res.partner'].search_read(
                [('is_allow_loan', '=', True),
                 ('parent_id','=',False)],
                ['name', 'city', 'state_id', 'zip', 'phone', 'email',
                 'mobile'], )
            leases_data = []
            lease_total_amount = 0
            leases = self.env['dev.loan.loan'].search([('state','=','approve')])
            for lease in leases:
                lease_total_amount = lease_total_amount + lease.loan_amount
                leas_start_data = lease.request_date + relativedelta.relativedelta(
                    months=1)
                leas_end_data = leas_start_data + relativedelta.relativedelta(
                    months=lease.loan_term)
                lease_values = {}
                lease_values['id'] = lease.id
                lease_values['name'] = lease.name
                lease_values['amount'] = lease.loan_amount
                lease_values['start_date'] = leas_start_data
                lease_values['lease_end_data'] = leas_end_data
                lease_values['description'] = lease.loan_description
                lease_values['industry'] = lease.industry_id.name
                leases_data.append(lease_values)
            payments_made = self.env['dev.loan.installment'].search_count(
                [('state', '=', 'paid')])
            remaining_payments = self.env['dev.loan.installment'].search_count(
                [('state', '=', 'unpaid')])
            total_payments = self.env['dev.loan.installment'].search_count([])
            unpaid_installments = self.env['dev.loan.installment'].search(
                [('state', '=', 'unpaid')])
            unpaid_total = sum(unpaid_installments.mapped('total_amount'))
            unpaid_total = round(unpaid_total,2)
            total_installments = self.env['dev.loan.installment'].search([])
            total_installment_amount = sum(
                total_installments.mapped('total_amount'))
            total_installment_amount = round(total_installment_amount, 2)
            notes = self.env['res.partner'].search_read(
                ['|', ('is_allow_loan', '=', True),
                 ('is_past_borrower', '=', True)],
                ['name', 'comment']
            )
            for note in notes:
                note['comment'] = html2plaintext(note['comment'])
            payment_history_content = []
            if data.get('lease'):
                payment_history = self.env['dev.loan.installment'].search(
                    [('loan_id', '=', data['lease'])])
                installments = payment_history.mapped('move_id')
                for payment in installments:
                    history_content = {}
                    history_content['id'] = payment.id,
                    history_content['invoice'] = payment.name,
                    history_content['invoice_date'] = payment.invoice_date,
                    history_content['deposit_date'] = payment.invoice_date,
                    history_content['amount_applied'] = payment.amount_total,
                    history_content['invoice_balance'] = payment.amount_residual,
                    payment_history_content.append(history_content)
                total_amount_applied = sum(installments.mapped('amount_total'))
                total_invoice_balance = sum(installments.mapped('amount_residual'))

                payment_history_detail = []
                cash_amount_applied_total = 0
                invoice_balance_total = 0
                for installment in installments:
                    payments = installment.mapped('matched_payment_ids')
                    payments = sorted(payments,key=lambda p: p.id)
                    installment_total = installment.amount_total
                    if payments:
                        for payment in payments:
                            installment_total = installment_total - payment.amount
                            payment_data = {}
                            invoice_balance = round(installment_total,2)
                            payment_data['id'] = payment.id
                            payment_data['invoice'] = installment.name
                            payment_data['check_no'] = payment.name
                            payment_data['deposit_date'] = payment.date
                            payment_data['date_created'] = payment.move_id.date
                            payment_data['cash_amount_applied'] = payment.amount
                            payment_data['invoice_balance'] = invoice_balance
                            cash_amount_applied_total = cash_amount_applied_total + payment.amount
                            invoice_balance_total = invoice_balance_total + invoice_balance
                            payment_history_detail.append(payment_data)
            else:
                payment_history = self.env['dev.loan.installment'].search([])
                installments = payment_history.mapped('move_id')
                for payment in installments:
                    history_content = {}
                    history_content['id'] = payment.id,
                    history_content['invoice'] = payment.name,
                    history_content['invoice_date'] = payment.invoice_date,
                    history_content['deposit_date'] = payment.invoice_date,
                    history_content['amount_applied'] = payment.amount_total,
                    history_content['invoice_balance'] = payment.amount_residual,
                    payment_history_content.append(history_content)
                total_amount_applied = sum(installments.mapped('amount_total'))
                total_invoice_balance = sum(installments.mapped('amount_residual'))

                payment_history_detail = []
                cash_amount_applied_total = 0
                invoice_balance_total = 0
                for installment in installments:
                    payments = installment.mapped('matched_payment_ids')
                    payments = sorted(payments,key=lambda p: p.id)
                    installment_total = installment.amount_total
                    if payments:
                        for payment in payments:
                            installment_total = installment_total -payment.amount
                            payment_data = {}
                            invoice_balance = round(installment_total,2)
                            payment_data['id'] = payment.id
                            payment_data['invoice'] = installment.name
                            payment_data['check_no'] = payment.name
                            payment_data['deposit_date'] = payment.date
                            payment_data['date_created'] = payment.move_id.date
                            payment_data['cash_amount_applied'] = payment.amount
                            payment_data['invoice_balance'] = invoice_balance
                            cash_amount_applied_total = cash_amount_applied_total + payment.amount
                            invoice_balance_total = invoice_balance_total + invoice_balance
                            payment_history_detail.append(payment_data)

            return {"partners": partners, "leases": leases_data,
                    "lease_total_amount": round(lease_total_amount,2),
                    "payments_made": payments_made,
                    "remaining_payments": remaining_payments,
                    "total_payments": total_payments,
                    "unpaid_total": unpaid_total,
                    "total_installment_amount": total_installment_amount,
                    "notes": notes,
                    "payment_history_content": payment_history_content,
                    "total_amount_applied": total_amount_applied,
                    "total_invoice_balance": total_invoice_balance,
                    "payment_history_detail": payment_history_detail,
                    "cash_amount_applied_total": round(cash_amount_applied_total,2),
                    "invoice_balance_total": round(invoice_balance_total,2),
                    }
    def fetch_customer_due_payments(self, data):
        if data.get('partner'):
            accounts = []
            past_due_by_customer_graph = []
            total_past_due = 0
            partner = self.env['res.partner'].browse(data.get('partner'))
            installments = self.env['dev.loan.installment'].search(
                [('client_id', '=', partner.id),('state','=','unpaid'),('loan_id.state','=','approve')])
            graph_content = {}
            graph_content['name'] = partner.name
            today = fields.date.today()
            current_due = installments.filtered(lambda x: x.date <= today)
            current_due = sum(current_due.mapped('total_amount'))
            last_10_days = today - relativedelta.relativedelta(days=10)
            last_10 = installments.filtered(lambda x: x.date <= last_10_days)
            last_10 = sum(last_10.mapped('total_amount'))
            last_30_days = today - relativedelta.relativedelta(days=30)
            last_30 = installments.filtered(lambda x: x.date <= last_30_days)
            last_30 = sum(last_30.mapped('total_amount'))
            last_60_days = today - relativedelta.relativedelta(days=60)
            last_60 = installments.filtered(lambda x: x.date <= last_60_days)
            last_60 = sum(last_60.mapped('total_amount'))
            last_90_days = today - relativedelta.relativedelta(days=90)
            last_90 = installments.filtered(lambda x: x.date <= last_90_days)
            last_90 = sum(last_90.mapped('total_amount'))
            total_past_due = total_past_due + last_10 + last_30 + last_60 + last_90
            customer_dues = {
                'id': partner.id,
                'Name':partner.name,
                'current_due': round(current_due, 2),
                'last_10': round(last_10, 2),
                'last_30': round(last_30, 2),
                'last_60': round(last_60, 2),
                'last_90': round(last_90, 2),
                'total_past_due': round(total_past_due, 2),
            }
            graph_content['value'] = round(total_past_due, 2)
            accounts.append(customer_dues)
            past_due_by_customer_graph.append(graph_content)
            return {'accounts': accounts,
                    "total_current_due": round(current_due, 2),
                    "last_10_total": round(last_10, 2),
                    "past_due_by_customer_graph": past_due_by_customer_graph,
                    "last_30_total": round(last_30, 2),
                    "last_60_total": round(last_60, 2),
                    "last_90_total": round(last_90, 2),
                    "total_due": round(total_past_due, 2)}
        else:
            partners = self.env['res.partner'].search(
                ['|', ('is_allow_loan', '=', True),
                 ('is_past_borrower', '=', True)])
            accounts = []
            past_due_by_customer_graph = []
            total_current_due = 0
            last_10_total = 0
            last_30_total = 0
            last_60_total = 0
            last_90_total = 0
            total_due = 0
            for partner in partners:
                installments = self.env['dev.loan.installment'].search([('client_id','=',partner.id),('state','=','unpaid'),('loan_id.state','=','approve')])
                customer_dues = {}
                graph_content = {}
                total_past_due = 0
                graph_content['name'] = partner.name
                today = fields.date.today()
                current_due = installments.filtered(lambda x: x.date <= today)
                current_due = sum(current_due.mapped('total_amount'))
                total_current_due = total_current_due + current_due
                last_10_days = today - relativedelta.relativedelta(days=10)
                last_10 = installments.filtered(lambda x: x.date <= last_10_days)
                last_10 = sum(last_10.mapped('total_amount'))
                last_10_total = last_10_total + last_10
                last_30_days = today - relativedelta.relativedelta(days=30)
                last_30 = installments.filtered(lambda x: x.date <= last_30_days)
                last_30 = sum(last_30.mapped('total_amount'))
                last_30_total = last_30_total + last_30
                last_60_days = today - relativedelta.relativedelta(days=60)
                last_60 = installments.filtered(lambda x: x.date <= last_60_days)
                last_60 = sum(last_60.mapped('total_amount'))
                last_60_total = last_60_total + last_60
                last_90_days = today - relativedelta.relativedelta(days=90)
                last_90 = installments.filtered(lambda x: x.date <= last_90_days)
                last_90 = sum(last_90.mapped('total_amount'))
                last_90_total = last_90_total + last_90
                total_past_due = total_past_due + last_10 + last_30 + last_60 + last_90
                total_due = total_due + total_past_due
                customer_dues['id'] = partner.id
                customer_dues['Name'] = partner.name
                customer_dues['current_due'] = round(current_due,2)
                customer_dues['last_10'] = round(last_10,2)
                customer_dues['last_30'] = round(last_30,2)
                customer_dues['last_60'] = round(last_60,2)
                customer_dues['last_90'] = round(last_90,2)
                customer_dues['total_past_due'] = round(total_past_due,2)
                # graph_content['name'] = round(last_90,2)
                graph_content['value'] = round(total_past_due,2)
                accounts.append(customer_dues)
                past_due_by_customer_graph.append(graph_content)
            return {
                'accounts':accounts,
                "total_current_due" : round(total_current_due,2),
                "last_10_total" : round(last_10_total,2),
                "past_due_by_customer_graph":past_due_by_customer_graph,
                "last_30_total" : round(last_30_total,2),
                "last_60_total" : round(last_60_total,2),
                "last_90_total" : round(last_90_total,2),
                "total_due" : round(total_due,2)
            }
    def fetch_lease_timeline_data(self,data):
        if data.get('partner'):
            lease_data = []
            lease_names = []
            leases = self.env['dev.loan.loan'].search([('client_id','=',data.get('partner'))])
            for rec in leases:
                data = []
                lease_names.append(rec.name)
                data.append(rec.name)
                data.append(rec.installment_start_date)
                data.append(rec.installment_end_date)
                lease_data.append(data)
            return {
                'lease_data': lease_data,
                'lease_names': lease_names,
                'current_date': fields.date.today()
            }
        else:
            lease_data = []
            lease_names = []
            leases = self.env['dev.loan.loan'].search([])
            for rec in leases:
                data = []
                lease_names.append(rec.name)
                data.append(rec.name)
                data.append(rec.installment_start_date)
                data.append(rec.installment_end_date)
                lease_data.append(data)
            return {
                'lease_data':lease_data,
                'lease_names':lease_names,
                'current_date':fields.date.today()
            }
    def fetch_market_penetration_data(self,data):
        market_penetration_data = []
        if data.get('partner'):
            partner = self.env['res.partner'].search([('id', '=', data['partner'])])
            delivery_address = partner.child_ids.filtered(lambda x: x.type == 'delivery')
            partner_information = {}
            geo_location = {}
            geo_location['lat'] = delivery_address.partner_latitude,
            geo_location['lng'] = delivery_address.partner_longitude,
            partner_information['name'] = partner.name
            partner_information['geo_location'] = geo_location
            market_penetration_data.append(partner_information)
        else:
            partners = self.env['res.partner'].search(
                ['|', ('is_allow_loan', '=', True),
                 ('is_past_borrower', '=', True),('parent_id','=',False)],
                [], )
            for rec in partners:
                partner_information = {}
                geo_location = {}
                delivery_address = rec.child_ids.filtered(
                    lambda x: x.type == 'delivery')
                if delivery_address:
                    geo_location['lat'] = delivery_address.partner_latitude,
                    geo_location['lng'] = delivery_address.partner_longitude,
                else:
                    geo_location['lat'] = rec.partner_latitude,
                    geo_location['lng'] = rec.partner_longitude,
                partner_information['name'] = rec.name
                partner_information['geo_location'] = geo_location
                market_penetration_data.append(partner_information)
        return {'market_penetration_data': market_penetration_data}
    def fetch_monthly_review_data(self,data):
        monthly_due_graph = []
        today = fields.date.today()
        last_10 = today - relativedelta.relativedelta(days=10)
        last_30 = today - relativedelta.relativedelta(days=30)
        last_60 = today - relativedelta.relativedelta(days=60)
        last_90 = today - relativedelta.relativedelta(days=90)
        last_120 = today - relativedelta.relativedelta(days=120)
        if data.get('partner'):
            installments = self.env['dev.loan.installment'].search(
                [('state', '=', 'unpaid'),('client_id','=',data['partner']),('loan_id.state','=','approve')])
            last_10_installments = installments.filtered(
                lambda x: x.date <= last_10)
            last_10_installments_due = sum(
                last_10_installments.mapped('total_amount'))
            monthly_due_graph.append(last_10_installments_due)
            last_30_installments = installments.filtered(
                lambda x: x.date <= last_30)
            last_30_installments_due = sum(
                last_30_installments.mapped('total_amount'))
            monthly_due_graph.append(last_30_installments_due)
            last_60_installments = installments.filtered(
                lambda x: x.date <= last_60)
            last_60_installments_due = sum(
                last_60_installments.mapped('total_amount'))
            monthly_due_graph.append(last_60_installments_due)
            last_90_installments = installments.filtered(
                lambda x: x.date <= last_90)
            last_90_installments_due = sum(
                last_90_installments.mapped('total_amount'))
            monthly_due_graph.append(last_90_installments_due)
            last_120_installments = installments.filtered(
                lambda x: x.date <= last_120)
            last_120_installments_due = sum(
                last_120_installments.mapped('total_amount'))
            monthly_due_graph.append(last_120_installments_due)
            industries = self.env['loan.industry'].search([])
            partners = self.env['res.partner'].search([('id','=',data['partner'])])
            remaining_balance_industry = []
            industry_name = []
            for industry in industries:
                industry_name.append(industry.name)
            for partner in partners:
                for industry in industries:
                    loans = self.env['dev.loan.loan'].search(
                        [('client_id', '=', partner.id),
                         ('industry_id', '=', industry.id)])
                    loan_installments = loans.installment_ids.filtered(
                        lambda x: x.date <= today and x.state == 'unpaid')
                    total_installment_due = sum(
                        loan_installments.mapped('total_amount'))
                    remaining_balance_industry.append(total_installment_due)
                # remaining_balance_industry.append(customer)
            leases_data = []
            lease_total_amount = 0
            leases = self.env['dev.loan.loan'].search(
                [('state', '=', 'approve'),('client_id','=',data['partner'])])
            for lease in leases:
                lease_total_amount = lease_total_amount + lease.loan_amount
                leas_start_data = lease.request_date + relativedelta.relativedelta(
                    months=1)
                leas_end_data = leas_start_data + relativedelta.relativedelta(
                    months=lease.loan_term)
                lease_values = {}
                lease_values['id'] = lease.id
                lease_values['name'] = lease.name
                lease_values['amount'] = lease.loan_amount
                lease_values['start_date'] = leas_start_data
                lease_values['lease_end_data'] = leas_end_data
                lease_values['description'] = lease.loan_description
                lease_values['industry'] = lease.industry_id.name
                leases_data.append(lease_values)
            partners = self.env['res.partner'].search_read(
                [('id','=',data['partner'])],
                ['name', 'city', 'state_id', 'zip', 'phone', 'email',
                 'mobile'], )
            if data.get('lease'):
                payment_history_content = []
                payment_history = self.env['dev.loan.installment'].search([('loan_id','=',data['lease'])])
                installments = payment_history.mapped('move_id')
                for payment in installments:
                    history_content = {}
                    history_content['id'] = payment.id,
                    history_content['invoice'] = payment.name,
                    history_content['invoice_date'] = payment.invoice_date,
                    history_content['deposit_date'] = payment.invoice_date,
                    history_content['amount_applied'] = payment.amount_total,
                    history_content['invoice_balance'] = payment.amount_residual,
                    payment_history_content.append(history_content)
                total_amount_applied = sum(installments.mapped('amount_total'))
                total_invoice_balance = sum(installments.mapped('amount_residual'))
                payment_history_detail = []
                cash_amount_applied_total = 0
                invoice_balance_total = 0
                for installment in installments:
                    payments = installment.mapped('matched_payment_ids')
                    payments = sorted(payments, key=lambda p: p.id)
                    installment_total = installment.amount_total
                    if payments:
                        for payment in payments:
                            installment_total = installment_total - payment.amount
                            payment_data = {}
                            invoice_balance = round(installment_total,2)
                            payment_data['id'] = payment.id
                            payment_data['invoice'] = installment.name
                            payment_data['check_no'] = payment.name
                            payment_data['deposit_date'] = payment.date
                            payment_data['date_created'] = payment.move_id.date
                            payment_data['cash_amount_applied'] = payment.amount
                            payment_data['invoice_balance'] = invoice_balance
                            payment_history_detail.append(payment_data)
                            cash_amount_applied_total = cash_amount_applied_total + payment.amount
                            invoice_balance_total = invoice_balance_total + invoice_balance
            else:
                payment_history_content = []
                payment_history = self.env['dev.loan.installment'].search([('client_id','=',data['partner'])])
                installments = payment_history.mapped('move_id')
                for payment in installments:
                    history_content = {}
                    history_content['id'] = payment.id,
                    history_content['invoice'] = payment.name,
                    history_content['invoice_date'] = payment.invoice_date,
                    history_content['deposit_date'] = payment.invoice_date,
                    history_content['amount_applied'] = payment.amount_total,
                    history_content['invoice_balance'] = payment.amount_residual,
                    payment_history_content.append(history_content)
                total_amount_applied = sum(installments.mapped('amount_total'))
                total_invoice_balance = sum(installments.mapped('amount_residual'))
                payment_history_detail = []
                payment_history = self.env['dev.loan.installment'].search([('client_id','=',data['partner'])])
                installments = payment_history.mapped('move_id')
                cash_amount_applied_total = 0
                invoice_balance_total = 0
                for installment in installments:
                    payments = installment.mapped('matched_payment_ids')
                    payments = sorted(payments, key=lambda p: p.id)
                    installment_total = installment.amount_total
                    if payments:
                        for payment in payments:
                            installment_total = installment_total - payment.amount
                            payment_data = {}
                            invoice_balance = round(installment_total, 2)
                            payment_data['id'] = payment.id
                            payment_data['invoice'] = installment.name
                            payment_data['check_no'] = payment.name
                            payment_data['deposit_date'] = payment.date
                            payment_data['date_created'] = payment.move_id.date
                            payment_data['cash_amount_applied'] = payment.amount
                            payment_data['invoice_balance'] = invoice_balance
                            payment_history_detail.append(payment_data)
                            cash_amount_applied_total = cash_amount_applied_total + payment.amount
                            invoice_balance_total = invoice_balance_total + invoice_balance
            return {
                'monthly_due_graph': monthly_due_graph,
                'payment_history_content': payment_history_content,
                "total_amount_applied": total_amount_applied,
                "total_invoice_balance": total_invoice_balance,
                "remaining_balance_industry": remaining_balance_industry,
                "industry_name": industry_name,
                # "customer_names": customer_names,
                "leases_data": leases_data,
                "lease_total_amount": lease_total_amount,
                "partners": partners,
                "payment_history_detail": payment_history_detail,
                "cash_amount_applied_total": cash_amount_applied_total,
                "invoice_balance_total": invoice_balance_total,
            }
        else:
            installments = self.env['dev.loan.installment'].search([('state','=','unpaid'),('loan_id.state','=','approve')])
            last_10_installments = installments.filtered( lambda x: x.date <= last_10)
            last_10_installments_due = sum(last_10_installments.mapped('total_amount'))
            monthly_due_graph.append(last_10_installments_due)
            last_30_installments = installments.filtered(
                lambda x: x.date <= last_30)
            last_30_installments_due = sum(
                last_30_installments.mapped('total_amount'))
            monthly_due_graph.append(last_30_installments_due)
            last_60_installments = installments.filtered(
                lambda x: x.date <= last_60)
            last_60_installments_due = sum(
                last_60_installments.mapped('total_amount'))
            monthly_due_graph.append(last_60_installments_due)
            last_90_installments = installments.filtered(
                lambda x: x.date <= last_90)
            last_90_installments_due = sum(
                last_90_installments.mapped('total_amount'))
            monthly_due_graph.append(last_90_installments_due)
            last_120_installments = installments.filtered(
                lambda x: x.date <= last_120)
            last_120_installments_due = sum(
                last_120_installments.mapped('total_amount'))
            monthly_due_graph.append(last_120_installments_due)
            industries = self.env['loan.industry'].search([])
            partners = self.env['res.partner'].search(
                ['|', ('is_allow_loan', '=', True),
                 ('is_past_borrower', '=', True), ('parent_id', '=', False)])
            remaining_balance_industry = []
            industry_name = []
            for industry in industries:
                industry_name.append(industry.name)

            for industry in industries:
                loans = self.env['dev.loan.loan'].search([('industry_id','=',industry.id)])
                loan_installments = loans.installment_ids.filtered(lambda x: x.date <= today and x.state == 'unpaid')
                total_installment_due = sum(loan_installments.mapped('total_amount'))
                remaining_balance_industry.append(round(total_installment_due,2))
            # remaining_balance_industry.append(customer)
            leases_data = []
            lease_total_amount = 0
            leases = self.env['dev.loan.loan'].search(
                [('state', '=', 'approve')])
            for lease in leases:
                lease_total_amount = lease_total_amount + lease.loan_amount
                leas_start_data = lease.request_date + relativedelta.relativedelta(
                    months=1)
                leas_end_data = leas_start_data + relativedelta.relativedelta(
                    months=lease.loan_term)
                lease_values = {}
                lease_values['id'] = lease.id
                lease_values['name'] = lease.name
                lease_values['amount'] = lease.loan_amount
                lease_values['start_date'] = leas_start_data
                lease_values['lease_end_data'] = leas_end_data
                lease_values['description'] = lease.loan_description
                lease_values['industry'] = lease.industry_id.name
                leases_data.append(lease_values)
            partners = self.env['res.partner'].search_read(
                [('is_allow_loan', '=', True),
                 ('parent_id', '=', False)],
                ['name', 'city', 'state_id', 'zip', 'phone', 'email',
                 'mobile'], )
            if data.get('lease'):
                payment_history_content = []
                payment_history = self.env['dev.loan.installment'].search([('loan_id','=',data['lease'])])
                installments = payment_history.mapped('move_id')
                for payment in installments:
                    history_content = {}
                    history_content['id'] = payment.id,
                    history_content['invoice'] = payment.name,
                    history_content['invoice_date'] = payment.invoice_date,
                    history_content['deposit_date'] = payment.invoice_date,
                    history_content['amount_applied'] = payment.amount_total,
                    history_content['invoice_balance'] = payment.amount_residual,
                    payment_history_content.append(history_content)
                total_amount_applied = sum(installments.mapped('amount_total'))
                total_invoice_balance = sum(installments.mapped('amount_residual'))

                payment_history_detail = []
                cash_amount_applied_total = 0
                invoice_balance_total = 0
                for installment in installments:
                    payments = installment.mapped('matched_payment_ids')
                    payments = sorted(payments, key=lambda p: p.id)
                    installment_total = installment.amount_total
                    if payments:
                        for payment in payments:
                            installment_total = installment_total - payment.amount
                            payment_data = {}
                            invoice_balance = round(installment_total, 2)
                            payment_data['id'] = payment.id
                            payment_data['invoice'] = installment.name
                            payment_data['check_no'] = payment.name
                            payment_data['deposit_date'] = payment.date
                            payment_data['date_created'] = payment.move_id.date
                            payment_data['cash_amount_applied'] = payment.amount
                            payment_data['invoice_balance'] = invoice_balance
                            cash_amount_applied_total = cash_amount_applied_total + payment.amount
                            invoice_balance_total = invoice_balance_total + invoice_balance
                            payment_history_detail.append(payment_data)
            else:
                payment_history_content = []
                payment_history = self.env['dev.loan.installment'].search([])
                installments = payment_history.mapped('move_id')
                for payment in installments:
                    history_content = {}
                    history_content['id'] = payment.id,
                    history_content['invoice'] = payment.name,
                    history_content['invoice_date'] = payment.invoice_date,
                    history_content['deposit_date'] = payment.invoice_date,
                    history_content['amount_applied'] = payment.amount_total,
                    history_content['invoice_balance'] = payment.amount_residual,
                    payment_history_content.append(history_content)
                total_amount_applied = sum(installments.mapped('amount_total'))
                total_invoice_balance = sum(installments.mapped('amount_residual'))

                payment_history_detail = []
                cash_amount_applied_total = 0
                invoice_balance_total = 0
                for installment in installments:
                    payments = installment.mapped('matched_payment_ids')
                    payments = sorted(payments, key=lambda p: p.id)
                    installment_total = installment.amount_total
                    if payments:
                        for payment in payments:
                            installment_total = installment_total - payment.amount
                            payment_data = {}
                            invoice_balance = round(installment_total, 2)
                            payment_data['id'] = payment.id
                            payment_data['invoice'] = installment.name
                            payment_data['check_no'] = payment.name
                            payment_data['deposit_date'] = payment.date
                            payment_data['date_created'] = payment.move_id.date
                            payment_data['cash_amount_applied'] = payment.amount
                            payment_data['invoice_balance'] = invoice_balance
                            cash_amount_applied_total = cash_amount_applied_total + payment.amount
                            invoice_balance_total = invoice_balance_total + invoice_balance
                            payment_history_detail.append(payment_data)
            return {
                'monthly_due_graph': monthly_due_graph,
                'payment_history_content':payment_history_content,
                "total_amount_applied":total_amount_applied,
                "total_invoice_balance":total_invoice_balance,
                "remaining_balance_industry":remaining_balance_industry,
                "industry_name":industry_name,
                "leases_data":leases_data,
                "lease_total_amount":lease_total_amount,
                "partners":partners,
                "payment_history_detail":payment_history_detail,
                "cash_amount_applied_total":cash_amount_applied_total,
                "invoice_balance_total":invoice_balance_total,
            }

    @api.model
    def fetch_lease_payment(self,lease):
        installments = self.env['dev.loan.installment'].search([('loan_id','=',lease)])
        invoiced_installments = installments.mapped('move_id')
        payment_history_content = []
        total_amount_applied = 0
        for payment in invoiced_installments:
            history_content = {}
            history_content['id'] = payment.id,
            history_content['invoice'] = payment.name,
            history_content['invoice_date'] = payment.invoice_date,
            history_content['deposit_date'] = payment.invoice_date,
            history_content['amount_applied'] = payment.amount_total,
            history_content['invoice_balance'] = payment.amount_residual,
            payment_history_content.append(history_content)
            total_amount_applied = payment.amount_total,
        total_amount_applied = total_amount_applied
        return {
            "payment_history_content":payment_history_content,
            'total_amount_applied':total_amount_applied,
        }

    @api.model
    def fetch_load_data(self, **kwargs):
        if kwargs.get('page') == 'leasing_lookup':
            data = self.fetch_leasing_lookup_data(kwargs)
            return data
        if kwargs.get('page') == 'past_due_accounts':
            data = self.fetch_customer_due_payments(kwargs)
            return data
        if kwargs.get('page') == 'lease_timelines':
            data = self.fetch_lease_timeline_data(kwargs)
            return data
        if kwargs.get('page') == "market_penetration":
            data = self.fetch_market_penetration_data(kwargs)
            return data
        if kwargs.get('page') == "monthly_review":
            data = self.fetch_monthly_review_data(kwargs)
            return data


    @api.model
    def fetch_past_due_payments(self, **kwargs):
        date_today = fields.date.today()
        last_10 = date_today - relativedelta.relativedelta(days=10)
        last_30 = date_today - relativedelta.relativedelta(days=30)
        last_60 = date_today - relativedelta.relativedelta(days=60)
        last_90 = date_today - relativedelta.relativedelta(days=90)
        if kwargs.get('partner'):
            installments = self.env['dev.loan.installment'].search(
                [('state', '=', 'unpaid'), ('loan_id.state', '=', 'approve'),('client_id','=',kwargs.get('partner')['id'])])
            current_installments = installments.filtered(
                lambda x: x.date <= date_today)
            current_due = sum(
                current_installments.mapped('total_amount'))
            last_10_installments = installments.filtered(
                lambda x: x.date <= last_10)
            last_10_due = sum(
                last_10_installments.mapped('total_amount'))
            last_10_due = round(last_10_due, 2)
            last_30_installments = installments.filtered(
                lambda x: x.date <= last_30)
            last_30_due = sum(
                last_30_installments.mapped('total_amount'))
            last_30_due = round(last_30_due, 2)
            last_60_installments = installments.filtered(
                lambda x: x.date <= last_60)
            last_60_due = sum(
                last_60_installments.mapped('total_amount'))
            last_60_due = round(last_60_due, 2)
            last_90_installments = installments.filtered(
                lambda x: x.date <= last_90)
            last_90_due = sum(
                last_90_installments.mapped('total_amount'))
            last_90_due = round(last_90_due, 2)
            return {
                "current_due": round(current_due, 2),
                "last_10_due": round(last_10_due, 2),
                "last_30_due": round(last_30_due, 2),
                "last_60_due": round(last_60_due, 2),
                "last_90_due": round(last_90_due, 2),
            }
        else:
            installments = self.env['dev.loan.installment'].search([('state','=','unpaid'),('loan_id.state','=','approve')])
            current_installments = installments.filtered( lambda x: x.date <= date_today)
            current_due = sum(
                current_installments.mapped('total_amount'))
            last_10_installments = installments.filtered( lambda x: x.date <= last_10)
            last_10_due = sum(
                last_10_installments.mapped('total_amount'))
            last_10_due = round(last_10_due, 2)
            last_30_installments = installments.filtered( lambda x: x.date <= last_30)
            last_30_due = sum(
                last_30_installments.mapped('total_amount'))
            last_30_due = round(last_30_due, 2)
            last_60_installments = installments.filtered( lambda x: x.date <= last_60)
            last_60_due = sum(
                last_60_installments.mapped('total_amount'))
            last_60_due = round(last_60_due, 2)
            last_90_installments = installments.filtered( lambda x: x.date <= last_90)
            last_90_due = sum(
                last_90_installments.mapped('total_amount'))
            last_90_due = round(last_90_due, 2)
            return {
                "current_due":round(current_due,2),
                "last_10_due":round(last_10_due,2),
                "last_30_due":round(last_30_due,2),
                "last_60_due":round(last_60_due,2),
                "last_90_due":round(last_90_due,2),
            }
