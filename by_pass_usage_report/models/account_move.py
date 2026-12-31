from odoo import models, api


class AccountMove(models.Model):
    _inherit = 'account.move'

    # =========================
    # MAIN DATA
    # =========================
    @api.model
    def get_vendor_bypass_report_data(self, **kwargs):
        date_from = kwargs.get('date_from')
        date_to = kwargs.get('date_to')
        user_name = kwargs.get('user_name')
        bypassing_reason = kwargs.get('bypassing_reason')

        query = """
            SELECT
                am.id,
                TO_CHAR(am.create_date, 'YYYY-MM-DD') AS create_date,
                am.name AS number,
                rp.name AS vendor_name,
                am.bypassing_reason,
                TO_CHAR(am.invoice_date, 'YYYY-MM-DD') AS bill_date,
                am.amount_total AS total,
                rp_user.name AS user,
                rc.name AS company_name
            FROM account_move am
            LEFT JOIN res_partner rp ON rp.id = am.partner_id
            LEFT JOIN res_users ru ON ru.id = am.create_uid
            LEFT JOIN res_partner rp_user ON rp_user.id = ru.partner_id
            LEFT JOIN res_company rc ON rc.id = am.company_id
            WHERE am.move_type = 'in_invoice'
              AND am.skip_approval = TRUE
        """

        params = []

        if date_from and date_to:
            query += " AND DATE(am.create_date) BETWEEN %s AND %s"
            params.extend([date_from, date_to])

        if user_name and user_name != 'all':
            query += " AND rp_user.name = %s"
            params.append(user_name)

        if bypassing_reason and bypassing_reason != 'all':
            query += " AND am.bypassing_reason = %s"
            params.append(bypassing_reason)

        query += " ORDER BY am.create_date DESC"

        self.env.cr.execute(query, tuple(params))
        return self.env.cr.dictfetchall()

    # =========================
    # FILTER OPTIONS
    # =========================
    @api.model
    def get_vendor_bypass_report_filters(self):
        self.env.cr.execute("""
            SELECT DISTINCT rp_user.name AS user_name
            FROM account_move am
            LEFT JOIN res_users ru ON ru.id = am.create_uid
            LEFT JOIN res_partner rp_user ON rp_user.id = ru.partner_id
            WHERE am.move_type = 'in_invoice'
              AND am.skip_approval = TRUE
              AND rp_user.name IS NOT NULL
            ORDER BY rp_user.name
        """)
        users = [row['user_name'] for row in self.env.cr.dictfetchall()]

        self.env.cr.execute("""
            SELECT DISTINCT am.bypassing_reason
            FROM account_move am
            WHERE am.move_type = 'in_invoice'
              AND am.skip_approval = TRUE
              AND am.bypassing_reason IS NOT NULL
            ORDER BY am.bypassing_reason
        """)
        reasons = [row['bypassing_reason'] for row in self.env.cr.dictfetchall()]

        return {
            'users': users,
            'reasons': reasons
        }

    # =========================
    # SUMMARY BY REASON
    # =========================
    @api.model
    def get_vendor_bypass_summary_by_reason(self, **kwargs):
        date_from = kwargs.get('date_from')
        date_to = kwargs.get('date_to')
        user_name = kwargs.get('user_name')
        bypassing_reason = kwargs.get('bypassing_reason')

        query = """
            SELECT
                am.bypassing_reason,
                COUNT(*) AS total_count,
                SUM(am.amount_total) AS total_amount
            FROM account_move am
            LEFT JOIN res_users ru ON ru.id = am.create_uid
            LEFT JOIN res_partner rp_user ON rp_user.id = ru.partner_id
            WHERE am.move_type = 'in_invoice'
              AND am.skip_approval = TRUE
        """

        params = []

        if date_from and date_to:
            query += " AND DATE(am.create_date) BETWEEN %s AND %s"
            params.extend([date_from, date_to])

        if user_name and user_name != 'all':
            query += " AND rp_user.name = %s"
            params.append(user_name)

        if bypassing_reason and bypassing_reason != 'all':
            query += " AND am.bypassing_reason = %s"
            params.append(bypassing_reason)

        query += """
            GROUP BY am.bypassing_reason
            ORDER BY total_amount DESC
        """

        self.env.cr.execute(query, tuple(params))
        return self.env.cr.dictfetchall()

    # =========================
    # EXPORT
    # =========================
    @api.model
    def export_vendor_bypass_report(self, **kwargs):
        data = self.get_vendor_bypass_report_data(**kwargs)

        return {
            'data': data,
            'headers': [
                'Create Date',
                'Number',
                'Vendor Name',
                'Bypassing Reason',
                'Bill Date',
                'Total',
                'User',
                'Company'
            ]
        }