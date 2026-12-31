# -*- coding: utf-8 -*-
from odoo import models, api


class BudgetDashboard(models.AbstractModel):
    """
    Abstract model that exposes budget dashboard data via a raw SQL query.
    Called from the JS widget via ORM call to `get_budget_dashboard_data`.

    Using AbstractModel (instead of TransientModel) avoids creating a
    database table — the model is purely used as a service endpoint.
    """
    _name = 'budget.dashboard'
    _description = 'Budget Dashboard'

    @api.model
    def get_budget_dashboard_data(self):
        """
        Execute the budget analytics SQL and return a JSON-serialisable
        list of dicts consumed directly by the OWL dashboard component.
        Filters records based on the project's company matching active companies.

        Returns:
            list[dict]: Each dict contains:
                budget_name, project_name, budget, department,
                benefits, manufacturing_supplies, funct,
                committed_amount, achieved_amount
        """
        # Get active company IDs from environment
        company_ids = self.env.companies.ids

        query = """
           SELECT
            ba.name AS budget_name,
            aa.name ->> 'en_US' AS project_name,

            -- Budget Amount Formatted
            '$ ' || TO_CHAR(COALESCE(bl.budget_amount, 0), 'FM999,999,999,999,990.00') AS budget,

            aaa.name ->> 'en_US' AS department,
            aa1.name ->> 'en_US' AS benefits,
            aa2.name ->> 'en_US' AS manufacturing_supplies,
            aa3.name ->> 'en_US' AS funct,

            -- Committed Amount Formatted (Achieved + Remaining Purchase Order Lines)
            '$ ' || TO_CHAR(COALESCE(achieved_calc.total, 0) + COALESCE(committed_calc.total, 0), 'FM999,999,999,999,990.00') AS committed_amount,

            -- Achieved Amount Formatted (Actuals from Analytic Lines)
            '$ ' || TO_CHAR(COALESCE(achieved_calc.total, 0), 'FM999,999,999,999,990.00') AS achieved_amount

        FROM budget_analytic ba
        JOIN budget_line bl ON bl.budget_analytic_id = ba.id
        LEFT JOIN account_analytic_account aa ON bl.account_id = aa.id
        LEFT JOIN account_analytic_account aaa ON bl.x_plan2_id = aaa.id
        LEFT JOIN account_analytic_account aa1 ON bl.x_plan3_id = aa1.id
        LEFT JOIN account_analytic_account aa2 ON bl.x_plan4_id = aa2.id
        LEFT JOIN account_analytic_account aa3 ON bl.x_plan5_id = aa3.id

        -- SUBQUERY: ACHIEVED (Actuals from Analytic Lines)
        LEFT JOIN LATERAL (
            SELECT SUM(aal.amount * CASE WHEN ba.budget_type = 'expense' THEN -1 ELSE 1 END) as total
            FROM account_analytic_line aal
            LEFT JOIN account_account acc ON acc.id = aal.general_account_id
            WHERE (bl.company_id IS NULL OR aal.company_id = bl.company_id)
              AND aal.date >= bl.date_from
              AND aal.date <= bl.date_to
              -- Matching Analytic Plans
              AND (bl.account_id IS NULL OR aal.account_id = bl.account_id)
              AND (bl.x_plan2_id IS NULL OR aal.x_plan2_id = bl.x_plan2_id)
              AND (bl.x_plan3_id IS NULL OR aal.x_plan3_id = bl.x_plan3_id)
              AND (bl.x_plan4_id IS NULL OR aal.x_plan4_id = bl.x_plan4_id)
              AND (bl.x_plan5_id IS NULL OR aal.x_plan5_id = bl.x_plan5_id)
              -- Filter by Account Type
              AND (
                  CASE 
                      WHEN ba.budget_type = 'expense' THEN (
                          SPLIT_PART(acc.account_type, '_', 1) = 'expense'
                          OR (acc.account_type IS NULL AND aal.category NOT IN ('invoice', 'other'))
                          OR (acc.account_type IS NULL AND aal.category = 'other' AND aal.amount < 0)
                      )
                      WHEN ba.budget_type = 'revenue' THEN (
                          SPLIT_PART(acc.account_type, '_', 1) = 'income'
                          OR (acc.account_type IS NULL AND aal.category = 'other' AND aal.amount > 0)
                      )
                      ELSE TRUE
                  END
              )
              AND (SPLIT_PART(acc.account_type, '_', 1) IN ('income', 'expense') OR acc.account_type IS NULL)
        ) achieved_calc ON TRUE

        -- SUBQUERY: COMMITTED (Pending Purchase Order Lines)
        LEFT JOIN LATERAL (
            SELECT SUM(
                (COALESCE(pol.price_subtotal, pol.price_unit * pol.product_qty) / po.currency_rate) 
                * ( (pol.product_qty - COALESCE(inv.qty, 0)) / NULLIF(pol.product_qty, 0) ) 
                * (dist.rate) 
                * CASE WHEN ba.budget_type = 'both' THEN -1 ELSE 1 END
            ) as total
            FROM purchase_order_line pol
            JOIN purchase_order po ON pol.order_id = po.id
            CROSS JOIN LATERAL jsonb_to_recordset(pol.analytic_json) AS dist(rate float, account_id float, x_plan2_id float, x_plan3_id float, x_plan4_id float, x_plan5_id float)
            LEFT JOIN (
                SELECT purchase_line_id, SUM(quantity) as qty 
                FROM account_move_line 
                WHERE parent_state = 'posted' GROUP BY purchase_line_id
            ) inv ON inv.purchase_line_id = pol.id
            WHERE po.state IN ('purchase', 'done')
              AND ba.budget_type != 'revenue'
              AND (bl.company_id IS NULL OR po.company_id = bl.company_id)
              AND po.date_order >= bl.date_from
              AND date_trunc('day', po.date_order) <= bl.date_to
              -- Matching IDs
              AND (bl.account_id IS NULL OR dist.account_id = bl.account_id)
              AND (bl.x_plan2_id IS NULL OR dist.x_plan2_id = bl.x_plan2_id)
              AND (bl.x_plan3_id IS NULL OR dist.x_plan3_id = bl.x_plan3_id)
              AND (bl.x_plan4_id IS NULL OR dist.x_plan4_id = bl.x_plan4_id)
              AND (bl.x_plan5_id IS NULL OR dist.x_plan5_id = bl.x_plan5_id)
        ) committed_calc ON TRUE

        -- Filter by project's company (account_analytic_account.company_id)
        WHERE aa.company_id IS NOT NULL 
          AND aa.company_id = ANY(%s)

        ORDER BY ba.name ASC;
        """

        self.env.cr.execute(query, (company_ids,))
        rows = self.env.cr.dictfetchall()

        result = []
        for row in rows:
            result.append({
                'budget_name': row.get('budget_name') or '',
                'project_name': row.get('project_name') or '',
                'budget': row.get('budget') or '$ 0.00',
                'department': row.get('department') or '',
                'benefits': row.get('benefits') or '',
                'manufacturing_supplies': row.get('manufacturing_supplies') or '',
                'funct': row.get('funct') or '',
                'committed_amount': row.get('committed_amount') or '$ 0.00',
                'achieved_amount': row.get('achieved_amount') or '$ 0.00',
            })
        return result