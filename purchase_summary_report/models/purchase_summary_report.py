# -*- coding: utf-8 -*-
from odoo import models, fields, tools, api

class PurchaseSummaryReport(models.Model):
    _name = 'purchase.summary.report'
    _description = 'Purchase Summary Report View'
    _auto = False
    _order = 'date_approve desc'

    order_reference = fields.Char(string='Order Reference', readonly=True)
    vendor_id = fields.Many2one('res.partner', string='Vendor', readonly=True)
    vendor_name = fields.Char(string='Vendor Name', readonly=True)
    date_approve = fields.Datetime(string='Date Approved', readonly=True)
    total_value = fields.Float(string='Total Value', readonly=True)
    invoice_status = fields.Selection([
        ('no', 'Nothing to Bill'),
        ('to invoice', 'Waiting Bills'),
        ('invoiced', 'Fully Billed'),
    ], string='Billing Status', readonly=True)
    open_po_age_days = fields.Float(string='Open PO Age (Days)', readonly=True)
    purchase_order_id = fields.Integer(string='Purchase Order ID', readonly=True)

    @api.model
    def get_report_data(self, date_from=None, date_to=None):
        """
        Fetch all records from the SQL view with optional date filtering
        and calculate summary metrics for the dashboard tiles.
        """
        domain = []
        if date_from:
            domain.append(('date_approve', '>=', date_from))
        if date_to:
            domain.append(('date_approve', '<=', date_to))
            
        records = self.search_read(domain, [])
        
        # Summary Tiles Calculation
        total_po_value = sum(r.get('total_value', 0) for r in records)
        total_po_count = len(records)
        
        unique_vendors = set(r.get('vendor_id')[0] for r in records if r.get('vendor_id'))
        total_vendor_count = len(unique_vendors)
        
        avg_po_value = (total_po_value / total_po_count) if total_po_count > 0 else 0
        
        open_pos = [r for r in records if r.get('invoice_status') == 'to invoice']
        open_po_count = len(open_pos)
        
        total_open_age = sum(r.get('open_po_age_days', 0) for r in open_pos)
        avg_open_po_age_days = (total_open_age / open_po_count) if open_po_count > 0 else 0
        
        return {
            'records': records,
            'tiles': {
                'total_po_value': total_po_value,
                'total_po_count': total_po_count,
                'total_vendor_count': total_vendor_count,
                'avg_po_value': avg_po_value,
                'open_po_count': open_po_count,
                'avg_open_po_age_days': avg_open_po_age_days,
            },
        }

    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute(f"""
            CREATE OR REPLACE VIEW {self._table} AS (
                SELECT
                    po.id AS id,
                    po.name AS order_reference,
                    po.amount_total AS total_value,
                    po.partner_id AS vendor_id,
                    rp.name AS vendor_name,
                    po.date_approve AS date_approve,
                    po.invoice_status AS invoice_status,
                    po.id AS purchase_order_id,
                    (CASE 
                        WHEN po.invoice_status = 'to invoice' 
                        THEN EXTRACT(EPOCH FROM (NOW() - po.date_approve)) / 86400.0 
                        ELSE 0 
                    END) AS open_po_age_days
                FROM purchase_order po
                LEFT JOIN res_partner rp ON rp.id = po.partner_id
                WHERE po.state NOT IN ('draft', 'sent', 'cancel')
            )
        """)
