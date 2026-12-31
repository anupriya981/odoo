from odoo import models, api


class SaleOrder(models.Model):
    _inherit = "sale.order"

    @api.model
    def get_pipeline_data(self):
        # Allowed company names
        allowed_names = [
            "RedGuard Diversified Structures",
            "Survive-A-Storm",
            "Extreme Storm Shelters",
            "Matador Structures",
        ]

        # Get enabled companies in current session
        enabled_companies = self.env.companies

        # Filter only allowed ones
        target_companies = enabled_companies.filtered(
            lambda c: c.name in allowed_names
        )

        if not target_companies:
            return []

        company_ids = tuple(target_companies.ids)

        query = """
            SELECT 
                so.date_order::date AS quote_sent_date,
                rp.name AS customer_name,
                so.amount_untaxed AS total_amount,
                so.est_installation_date::date AS req_install_date,
                cl.name AS opportunity_name,
                cl.probability AS projection_probability,
                rc.name AS branch_name

            FROM sale_order so
            INNER JOIN crm_lead cl ON so.opportunity_id = cl.id
            INNER JOIN res_partner rp ON so.partner_id = rp.id
            INNER JOIN res_company rc ON so.company_id = rc.id

            WHERE 
                so.state NOT IN ('cancel','draft')
                AND so.is_rental_order = false
                AND cl.probability >= 50
                AND so.company_id IN %s
        """

        self.env.cr.execute(query, (company_ids,))
        return self.env.cr.dictfetchall()
