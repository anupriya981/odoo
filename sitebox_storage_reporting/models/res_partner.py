from odoo import api, fields, models


class ResPartner(models.Model):
    _inherit = 'res.partner'

    # ---------------------------------------------------------
    # Credit Hold Boolean Field
    # ---------------------------------------------------------
    credit_hold = fields.Boolean(
        string="Credit Hold",
        help="If enabled, customer is on credit hold.",
        default=False,
        tracking=True
    )

    @api.model
    def get_delivery_address(self):
        company_ids = tuple(self.env.companies.ids)

        query = """
                       SELECT 
                           CASE 
                               WHEN c.id IS NOT NULL THEN p.name || ' - ' || c.name 
                               ELSE p.name 
                           END AS customer_name,
                           COALESCE(NULLIF(c.partner_latitude, 0), NULLIF(p.partner_latitude, 0)) AS latitude,
                           COALESCE(NULLIF(c.partner_longitude, 0), NULLIF(p.partner_longitude, 0)) AS longitude
                       FROM res_partner p
                       JOIN res_company comp ON p.company_id = comp.id
                       LEFT JOIN res_partner c 
                           ON p.id = c.parent_id
                           AND c.type = 'delivery'
                           AND c.active = true
                           AND c.partner_latitude IS NOT NULL
                       WHERE 
                           p.active = true
                           AND p.parent_id IS NULL
                           AND comp.id IN %s
                           AND COALESCE(
                               NULLIF(c.partner_latitude, 0),
                               NULLIF(p.partner_latitude, 0)
                           ) IS NOT NULL
                   """

        self.env.cr.execute(query, (company_ids,))
        result = self.env.cr.dictfetchall()
        market_penetration_data = []
        for rec in result:
            partner_information = {}
            geo_location = {}

            geo_location['lat'] = rec['latitude'],
            geo_location['lng'] = rec['longitude'],
            partner_information['name'] = rec['customer_name']
            partner_information['geo_location'] = geo_location
            market_penetration_data.append(partner_information)
        return {'market_penetration_data': market_penetration_data}

    @api.model
    def get_customers(self, salesperson_ids=None):
        company_ids = self.env.companies.ids

        # --- SECURITY CHECK ---
        # If user is not System Admin, force filter to their own records only
        if not self.env.user.has_group('base.group_system'):
            salesperson_ids = [self.env.uid]
        # ----------------------

        params = [tuple(company_ids)]
        sales_filter = ""
        if salesperson_ids:
            sales_filter = "AND COALESCE(am.invoice_user_id, rp.user_id) IN %s"
            params.append(tuple(salesperson_ids))

        query = f"""
                SELECT 
                    rp.id, 
                    rp.name
                FROM account_move_line aml
                JOIN account_move am ON aml.move_id = am.id
                JOIN res_partner rp ON aml.partner_id = rp.id
                JOIN account_account acc ON aml.account_id = acc.id
                WHERE aml.company_id IN %s 
                  AND acc.account_type = 'asset_receivable'
                  AND aml.reconciled IS FALSE
                  AND am.state = 'posted'
                  {sales_filter}
                GROUP BY rp.id, rp.name
                HAVING SUM(aml.amount_residual) != 0
                ORDER BY rp.name ASC
            """
        self.env.cr.execute(query, tuple(params))
        return self.env.cr.dictfetchall()

    @api.model
    def get_aged_receivable_data(self, customer_ids=None, salesperson_ids=None):
        company_ids = self.env.companies.ids
        currency_symbol = self.env.company.currency_id.symbol or '$'

        # --- SECURITY CHECK ---
        # Ensure non-admins cannot bypass filters via RPC calls
        if not self.env.user.has_group('sitebox_storage_reporting.group_collection_manager'):
            salesperson_ids = [self.env.uid]
        # ----------------------

        params = [tuple(company_ids)]
        extra_filters = ""

        if customer_ids:
            extra_filters += " AND rp.id = ANY(%s)"
            params.append(list(customer_ids))

        if salesperson_ids:
            extra_filters += " AND COALESCE(am.invoice_user_id, rp.user_id) = ANY(%s)"
            params.append(list(salesperson_ids))

        query = f"""
                SELECT
                    rp.id AS partner_id,
                    MAX(rp.name) AS customer_name,
                    COALESCE(SUM(CASE WHEN CURRENT_DATE <= COALESCE(aml.date_maturity, aml.date) THEN aml.amount_residual ELSE 0 END), 0) AS current_due,
                    COALESCE(SUM(CASE WHEN CURRENT_DATE - COALESCE(aml.date_maturity, aml.date) BETWEEN 1 AND 30 THEN aml.amount_residual ELSE 0 END), 0) AS overdue_30_days,
                    COALESCE(SUM(CASE WHEN CURRENT_DATE - COALESCE(aml.date_maturity, aml.date) BETWEEN 31 AND 60 THEN aml.amount_residual ELSE 0 END), 0) AS overdue_60_days,
                    COALESCE(SUM(CASE WHEN CURRENT_DATE - COALESCE(aml.date_maturity, aml.date) BETWEEN 61 AND 90 THEN aml.amount_residual ELSE 0 END), 0) AS overdue_90_days,
                    COALESCE(SUM(CASE WHEN CURRENT_DATE - COALESCE(aml.date_maturity, aml.date) BETWEEN 91 AND 120 THEN aml.amount_residual ELSE 0 END), 0) AS overdue_120_days,
                    COALESCE(SUM(CASE WHEN CURRENT_DATE - COALESCE(aml.date_maturity, aml.date) > 120 THEN aml.amount_residual ELSE 0 END), 0) AS overdue_120_plus_days,
                    COALESCE(SUM(aml.amount_residual), 0) AS total_due,
                    MAX(rp.phone) AS telephone,
                    MAX(COALESCE(sales_partner.name, 'Unassigned')) AS salesperson,
                    CASE WHEN BOOL_OR(rp.credit_hold) THEN 'Y' ELSE 'N' END AS credit_hold
                FROM account_move_line aml
                JOIN account_move am ON aml.move_id = am.id
                JOIN res_partner rp ON aml.partner_id = rp.id
                JOIN account_account acc ON aml.account_id = acc.id
                LEFT JOIN res_users ru ON COALESCE(am.invoice_user_id, rp.user_id) = ru.id
                LEFT JOIN res_partner sales_partner ON ru.partner_id = sales_partner.id
                WHERE am.state = 'posted' AND acc.account_type = 'asset_receivable'
                  AND aml.reconciled IS FALSE AND aml.amount_residual != 0 AND aml.company_id IN %s
                  {extra_filters}
                GROUP BY rp.id
                HAVING SUM(aml.amount_residual) != 0
                ORDER BY MAX(rp.name) ASC
            """
        self.env.cr.execute(query, tuple(params))
        results = self.env.cr.dictfetchall()

        for row in results:
            row['currency_symbol'] = currency_symbol

        return results
        # ---------------------------------------------------------
        # Clean & Format Data
        # ---------------------------------------------------------
        for rec in results:

            # Convert boolean → Y / N
            rec['credit_hold'] = 'Y' if rec.get('credit_hold') else 'N'

            # Ensure numeric values are never None
            for key in [
                'current_due',
                'overdue_30_days',
                'overdue_60_days',
                'overdue_90_days',
                'overdue_120_plus_days',
                'total_due',
                'credit_limit'
            ]:
                rec[key] = float(rec.get(key) or 0.0)

            # Clean text fields
            rec['telephone'] = rec.get('telephone') or ''
            rec['salesperson'] = rec.get('salesperson') or 'Unassigned'

        return results
