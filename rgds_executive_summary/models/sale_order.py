# -*- coding: utf-8 -*-

from odoo import api, fields, models
from datetime import date


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    @api.model
    def get_rgds_executive_summary(self):
        query = f"""SELECT 
                -- 1. Survive-A-Storm
                COALESCE(sales.sas_po, 0) AS "Survive_A_Storm_PO_Amount",
                COALESCE(sales.sas_count, 0) AS "Survive_A_Storm_Contracts",
            
                -- 2. Extreme Storm Shelters
                COALESCE(sales.ess_po, 0) AS "Extreme_Storm_Shelters_PO_Amount",
                COALESCE(sales.ess_count, 0) AS "Extreme_Storm_Shelters_Contracts",
            
                -- 3. Matador Structures
                COALESCE(sales.matador_po, 0) AS "Matador_Structures_PO_Amount",
                COALESCE(sales.matador_count, 0) AS "Matador_Structures_Contracts",
            
                -- 4. Totals (From CRM and Sales)
                COALESCE(crm.projected_revenue, 0) AS "Total_Projected",
                COALESCE(sales.total_po, 0) AS "YTD_Total"
            
            FROM (
                -- WORKER 1: Your Sales Logic (Pivoted into columns)
                SELECT 
                    -- Survive-A-Storm
                    SUM(CASE WHEN rc.name = 'Survive-A-Storm' THEN so.amount_total ELSE 0 END) AS sas_po,
                    COUNT(CASE WHEN rc.name = 'Survive-A-Storm' THEN so.id END) AS sas_count,
                    
                    -- Extreme Storm Shelters
                    SUM(CASE WHEN rc.name = 'Extreme Storm Shelters' THEN so.amount_total ELSE 0 END) AS ess_po,
                    COUNT(CASE WHEN rc.name = 'Extreme Storm Shelters' THEN so.id END) AS ess_count,
                    
                    -- Matador Structures
                    SUM(CASE WHEN rc.name = 'Matador Structures' THEN so.amount_total ELSE 0 END) AS matador_po,
                    COUNT(CASE WHEN rc.name = 'Matador Structures' THEN so.id END) AS matador_count,
                    
                    -- Combined Total of all 3
                    SUM(so.amount_total) AS total_po
            
                FROM sale_order so
                JOIN res_company rc ON rc.id = so.company_id
                WHERE 
                    so.state = 'sale'
                    AND rc.name IN ('Survive-A-Storm', 'Extreme Storm Shelters', 'Matador Structures')
            ) sales
            
            CROSS JOIN (
                -- WORKER 2: CRM Expected Revenue Logic
                SELECT 
                    SUM(cl.expected_revenue) AS projected_revenue
                FROM crm_lead cl
            JOIN res_company rc ON rc.id = cl.company_id
                WHERE 
                    cl.type = 'opportunity' 
                    AND cl.active = true AND rc.name IN ('Survive-A-Storm','Extreme Storm Shelters','Matador Structures')
            ) crm;
            """
        pipeline_table_query =  f"""SELECT
            rp.name AS customer,
            SUM(COALESCE(cl.expected_revenue,0)) AS total_expected_revenue
            FROM crm_lead cl
            JOIN res_partner rp ON rp.id = cl.partner_id
            JOIN res_company rc ON rc.id = cl.company_id
            WHERE rc.name = 'Survive-A-Storm' and cl.active = true
            GROUP BY rp.name;
            """

        self.env.cr.execute(query)
        sales_query = self.env.cr.dictfetchone()

        self.env.cr.execute(pipeline_table_query)
        pipeline_table = self.env.cr.dictfetchall()

        return {
            'sales_query' : sales_query,
            'pipeline_table' : pipeline_table,
        }

    @api.model
    def get_combined_ytp_graph(self, from_date=None, to_date=None):
        """"""

        if not from_date:
            from_date = date.today().replace(month=1, day=1)  # First day of current year
        if not to_date:
            to_date = date.today()
        graph_query = f"""WITH params AS (
                 -- Set variables to the 1st of the month
                 SELECT 
                     '{from_date}'::date AS start_m, 
                     '{to_date}'::date AS end_m
             ),
             target_companies AS (
                 SELECT id 
                 FROM res_company 
                 WHERE name IN ('Survive-A-Storm', 'Extreme Storm Shelters','Matador Structures')
             ),
             months AS (
                 -- Generate timeline 
                 SELECT generate_series(start_m, end_m, '1 month') AS month_start
                 FROM params
             ),
             combined_data AS (
                 -- Sales 
                 SELECT DATE_TRUNC('month', date_order) AS month, amount_total AS sale, 0 AS proj
                 FROM sale_order
                 CROSS JOIN params
                 WHERE company_id IN (SELECT id FROM target_companies) 
                   AND state IN ('sale') 
                   -- Compare the truncated month directly
                   AND DATE_TRUNC('month', date_order) BETWEEN start_m AND end_m

                 UNION ALL

                 -- Leads
                 SELECT DATE_TRUNC('month', create_date) AS month, 0 AS sale, expected_revenue AS proj
                 FROM crm_lead
                 CROSS JOIN params
                 WHERE company_id IN (SELECT id FROM target_companies) 
                   AND active = true 
                   AND type = 'opportunity' 
                   -- Compare the truncated month directly
                   AND DATE_TRUNC('month', create_date) BETWEEN start_m AND end_m
             )
             SELECT 
                 TO_CHAR(m.month_start, 'Month YYYY') AS month,
                 COALESCE(SUM(c.sale), 0) AS total_sales,
                 COALESCE(SUM(c.proj), 0) AS total_projection
             FROM 
                 months m
             LEFT JOIN combined_data c ON m.month_start = c.month
             GROUP BY 
                 m.month_start
             ORDER BY 
                 m.month_start;
             """
        self.env.cr.execute(graph_query)
        sales_graph_query = self.env.cr.dictfetchall()

        return sales_graph_query

    @api.model
    def get_commercial_pipeline_overview(self):
        """"""

        graph_query = f"""SELECT
            so.est_installation_date::date AS installation_date,
            SUM(COALESCE(so.amount_total,0)) AS total_sales_amount
            FROM sale_order so
            JOIN crm_lead l ON l.id = so.opportunity_id
            JOIN res_company rc ON rc.id = so.company_id
            WHERE rc.name = 'Survive-A-Storm' AND l.probability > 50
            GROUP BY so.est_installation_date::date
            ORDER BY so.est_installation_date::date;
                        """
        pipeline_graph = f"""SELECT
            so.est_installation_date::date AS installation_date,
            SUM(COALESCE(so.amount_total,0)) AS total_sales_amount
            FROM sale_order so
            JOIN crm_lead l ON l.id = so.opportunity_id
            JOIN res_company rc ON rc.id = so.company_id
            WHERE rc.name = 'Survive-A-Storm'
            AND so.est_installation_date IS NOT NULL
            GROUP BY so.est_installation_date::date
            ORDER BY so.est_installation_date::date;
            """
        self.env.cr.execute(graph_query)
        prob_values = self.env.cr.dictfetchall()
        self.env.cr.execute(pipeline_graph)
        pipeline_graph = self.env.cr.dictfetchall()

        return {
            'get_probability_values': prob_values,
            'get_pipeline_graph': pipeline_graph
        }

    @api.model
    def get_profit_overview(self):
        """"""
        profit_query = f"""SELECT
            pp.id AS product_id,
            pt.name ->> 'en_US' AS product_name,
            pc.name AS category_name,
            
            -- 1. Available Quantity (On Hand for this specific product)
            COALESCE(sq_agg.on_hand, 0) AS available_qty,
            
            -- 2. Demand Quantity (Outgoing - Incoming for this specific product)
            -- Logic: On Hand - (On Hand + Incoming - Outgoing) = Outgoing - Incoming
            COALESCE(sm_out_agg.outgoing, 0) - COALESCE(sm_in_agg.incoming, 0) AS demand_qty
            
            FROM product_product pp
            JOIN product_template pt ON pt.id = pp.product_tmpl_id
            JOIN product_category pc ON pc.id = pt.categ_id
            
            -- Aggregate On Hand from Internal Locations per product    
            LEFT JOIN (
                SELECT sq.product_id, SUM(sq.quantity) AS on_hand
                FROM stock_quant sq
                JOIN stock_location sl ON sq.location_id = sl.id
                WHERE sl.usage = 'internal' AND sl.active = true AND sl.scrap_location = false AND sl.complete_name NOT LIKE 'Partners/Customers/Rental%'
                GROUP BY sq.product_id
            ) sq_agg ON sq_agg.product_id = pp.id
            
            -- Aggregate Incoming moves per product
            LEFT JOIN (
                SELECT sm.product_id, SUM(sm.product_uom_qty) AS incoming
                FROM stock_move sm
                JOIN stock_location sl_dest ON sm.location_dest_id = sl_dest.id
                JOIN stock_location sl_src ON sm.location_id = sl_src.id
                WHERE sm.state IN ('waiting', 'confirmed', 'assigned', 'partially_available')
                  AND sl_dest.usage = 'internal'
                  AND sl_src.usage != 'internal'
                GROUP BY sm.product_id
            ) sm_in_agg ON sm_in_agg.product_id = pp.id
            
            -- Aggregate Outgoing moves per product
            LEFT JOIN (
                SELECT sm.product_id, SUM(sm.product_uom_qty) AS outgoing
                FROM stock_move sm
                JOIN stock_location sl_src ON sm.location_id = sl_src.id
                JOIN stock_location sl_dest ON sm.location_dest_id = sl_dest.id
                WHERE sm.state IN ('waiting', 'confirmed', 'assigned', 'partially_available')
                  AND sl_src.usage = 'internal'
                  AND sl_dest.usage != 'internal'
                GROUP BY sm.product_id
            ) sm_out_agg ON sm_out_agg.product_id = pp.id
            
            -- Apply category condition here
            WHERE pc.name = 'LeaseFleet'  -- Replace 123 with your target category ID
            
            ORDER BY pt.name;
                    """
        self.env.cr.execute(profit_query)
        profit_data = self.env.cr.dictfetchall()

        return profit_data
