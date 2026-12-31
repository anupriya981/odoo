from odoo import api, models


class StockLot(models.Model):
    _inherit = "stock.lot"

    @api.model
    def default_stock_lot(self, selectedYards=None):
        selectedYards = selectedYards or []
        company_ids = self.env.companies.ids

        # 🔹 Dynamic warehouse filter
        warehouse_filter = ""
        params = [company_ids]

        # If yards are selected, add the filter
        if selectedYards:
            # Use = ANY(%s) which expects a list/tuple
            warehouse_filter = "AND sw.id = ANY(%s)"
            params.append(selectedYards)

        query = f"""
            SELECT
                sw.id   AS warehouse_id,
                sw.name AS yard,
                COALESCE(pt.name::jsonb ->> 'en_US', pt.name::text) AS product_name,
                SUM(sq.quantity) AS total_units
            FROM stock_quant sq
            JOIN product_product pp ON sq.product_id = pp.id
            JOIN product_template pt ON pp.product_tmpl_id = pt.id
            JOIN stock_location sl ON sq.location_id = sl.id
            LEFT JOIN stock_warehouse sw ON sl.warehouse_id = sw.id
            WHERE
                sl.usage = 'internal'
                AND sq.company_id = ANY(%s)
                {warehouse_filter}
            GROUP BY
                sw.id, sw.name, 
                COALESCE(pt.name::jsonb ->> 'en_US', pt.name::text)
            ORDER BY
                sw.name ASC,
                total_units DESC
        """

        self.env.cr.execute(query, tuple(params))
        return self.env.cr.dictfetchall()