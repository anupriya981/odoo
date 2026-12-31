# -*- coding: utf-8 -*-
from odoo import fields, models, api
import io
import base64
from openpyxl import Workbook


class AccountMove(models.Model):
    _inherit = 'account.move'

    def generate_lion_doll_template(self):
        # Create workbook once
        wb = Workbook()
        ws = wb.active
        ws.title = "Service Entries"

        # Header row
        headers = [
            " ", "PO Number", "PO Line", "Acct Assig. Cat", "G/L Account", "Work Order",
            "Cost Center", "Business Area", "WBS Element", "Short Text",
            "Period Start", "Period End", "Int. pers. Rsp.", "External Service Number",
            "Quantity", "Name", "Period End", " ", " ", " ", " ", "Total"
        ]
        ws.append(headers)

        # Add all invoice lines from all records
        for rec in self:
            po_number = rec.line_ids.sale_line_ids.order_id.customer_po

            for line in rec.invoice_line_ids:
                start_date = (
                    line.sale_line_ids.rental_start_date
                    if rec.line_ids.sale_line_ids.order_id.is_rental_order
                    else rec.invoice_date
                )
                end_date = (
                    line.sale_line_ids.rental_end_date
                    if rec.line_ids.sale_line_ids.order_id.is_rental_order
                    else rec.invoice_date
                )
                quantity = (end_date - start_date).days + 1 if start_date and end_date else 0

                external_service_number = ""
                rate = 0
                if rec.partner_id.applicable_contract_ids:
                    for contract in rec.partner_id.applicable_contract_ids:
                        if contract.status_id.name == 'Active':
                            for product_line in contract.product_pricing_detail_line_ids:
                                product_product = rec.env['product.product'].search(
                                    [('product_tmpl_id', '=', product_line.product_id.id)],
                                    limit=1
                                )
                                if line.product_id == product_product:
                                    external_service_number = product_line.customer_product_name
                                    rate = product_line.rate

                ws.append([
                    1,
                    po_number or "",   # PO Number
                    1,                 # PO Line
                    "", "", "", "", "", "",
                    rec.name or "",    # Short Text (Invoice Number)
                    start_date,
                    end_date,
                    "default",         # Int. pen. Rep.
                    external_service_number or "",
                    quantity,
                    rec.invoice_origin or "",
                    end_date,
                    " ", " ", " ", " ",
                    quantity * rate,
                ])

        # Save workbook to memory once after all records
        fp = io.BytesIO()
        wb.save(fp)
        fp.seek(0)
        file_data = fp.read()
        fp.close()

        # Create attachment
        file_name = "LionDoll_Template_All_Invoices.xlsx"
        attachment = self.env['ir.attachment'].create({
            'name': file_name,
            'type': 'binary',
            'datas': base64.b64encode(file_data),
            'res_model': 'account.move',
            'res_id': self.ids[0],  # link to first invoice (or could skip linking)
            'mimetype': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        })

        # Return download action
        return {
            'type': 'ir.actions.act_url',
            'url': f'/web/content/{attachment.id}?download=true',
            'target': 'self',
        }