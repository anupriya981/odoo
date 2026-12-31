# -*- coding: utf-8 -*-

from odoo import models, api


class MrpCapacityDashboard(models.Model):
    _name = 'mrp.capacity.dashboard'
    _description = 'MRP Capacity Dashboard'

    @api.model
    def get_capacity_demand_data(
            self,
            date_from=False,
            date_to=False,
            cp=None,
            so=None,
            facility_ids=None
    ):
        filters = []
        params = []

        if date_from and date_to:
            filters.append("mp.date_start::date BETWEEN %s AND %s")
            params.extend([date_from, date_to])

        if facility_ids:

            if len(facility_ids) == 1:
                filters.append("rc.id = %s")
                params.append(facility_ids[0])
            else:
                filters.append("rc.id = ANY(%s)")
                params.append(facility_ids)
        else:
            facility_ids = self.env.companies.ids
            if len(facility_ids) == 1:
                filters.append("rc.id = %s")
                # filters = " AND rc.id = %s"
                params.append(facility_ids[0])
            else:
                filters.append("rc.id = ANY(%s)")
                params.append(facility_ids)


        if cp and cp != "All":
            filters.append("cl.custom_project_no = %s")
            params.append(cp)

        if so and so != "All":
            filters.append("so.name = %s")
            params.append(so)

        base_conditions = """
            wo.state NOT IN ('done')
            AND mp.state NOT IN ('done', 'cancel')
        """
        if filters:
            base_conditions += " AND " + " AND ".join(filters)
        query=f"""SELECT
            -- 1. Date Axis
            mp.date_start::date AS date_day,
        
            -- 2. Identifiers
            rc.name AS facility,
            cl.custom_project_no AS cp_number,
            so.name AS so_number,
            mp.name AS work_ticket_number,
            wo.name AS operation_name,
            -- 3. Demand Calculations
            SUM(COALESCE(wo.duration_expected, 0) / 60.0) AS total_demand_hours,
            SUM(CASE WHEN wo.state = 'ready' THEN (COALESCE(wo.duration_expected, 0) / 60.0) ELSE 0 END) AS new_demand_hours,
            SUM(CASE WHEN wo.state = 'progress' THEN (COALESCE(wo.duration_expected, 0) / 60.0) ELSE 0 END) AS on_floor_demand_hours,
            SUM(CASE WHEN wo.state IN ('blocked') THEN (COALESCE(wo.duration_expected, 0) / 60.0) ELSE 0 END) AS on_hold_demand_hours,
        
            -- 4. Capacity (UPDATED FOR ODOO 19)
            COALESCE(
                (SELECT SUM(wcc.capacity) 
                 FROM mrp_workcenter_capacity wcc 
                 WHERE wcc.workcenter_id = wc.id), 
            1) AS daily_workcenter_capacity
        FROM
            mrp_workorder wo
        INNER JOIN mrp_production mp ON wo.production_id = mp.id
        INNER JOIN mrp_workcenter wc ON wo.workcenter_id = wc.id
        INNER JOIN res_company rc ON wc.company_id = rc.id
        
        -- STRICT JOINS: Enforces the Lead -> SO -> MO workflow (if we need to get data for those records without SO and CP use LEFT JOIN for both)
        LEFT JOIN sale_order so ON mp.origin = so.name
        LEFT JOIN crm_lead cl ON so.opportunity_id = cl.id
        
        WHERE 
            mp.state NOT IN ('done', 'cancel')
            -- AND wo.production_date IS NOT NULL  -- Filter out unscheduled work
        
        GROUP BY
            mp.date_start::date,
            rc.name,
            cl.custom_project_no,
            so.name,
            mp.name,
            wo.name,
            wc.id;

        """
        self.env.cr.execute(query, params)
        result = self.env.cr.dictfetchall()

        return result

    @api.model
    def get_tile_summary(self, date_from=None, date_to=None, facility_ids=None):

        sub_date_filter = ""
        sub_date_params = []

        if date_from and date_to:
            sub_date_filter = "AND sub_mp.date_start::date BETWEEN %s AND %s"
            sub_date_params.extend([date_from, date_to])

        facility_filter = ""
        facility_params = []

        if facility_ids:
            company_names = self.env['res.company'].browse(facility_ids).mapped('name')
        else:
            company_names = self.env.companies.mapped('name')

        if len(company_names) == 1:
            facility_filter = "(%s)"
            facility_params.append(company_names[0])
        else:
            facility_filter = "(" + ",".join(["%s"] * len(company_names)) + ")"
            facility_params.extend(company_names)
        main_date_filter = ""
        main_date_params = []

        if date_from and date_to:
            main_date_filter = "AND mp.date_start::date BETWEEN %s AND %s"
            main_date_params.extend([date_from, date_to])

        query = f"""WITH Raw_Data AS (
                SELECT 
                    (SELECT 
                        COUNT(*) 
                        - COALESCE(SUM(holiday::numeric), 0) 
                        - (COALESCE(SUM(half_day_holiday::numeric), 0) * 0.5)
                     FROM holiday_data
                     WHERE name BETWEEN CURRENT_DATE AND MAKE_DATE(EXTRACT(YEAR FROM CURRENT_DATE)::integer, 12, 31)
                       AND weekday_name NOT IN ('Saturday', 'Sunday')
                    ) AS working_days,
                    
                    -- 2. Distinct Employee Count (From the M2M Workcenter Relation Table)
                    (SELECT COUNT(DISTINCT rel.hr_employee_id) 
                     FROM hr_employee_mrp_workcenter_rel rel
                     JOIN mrp_workcenter wc ON rel.mrp_workcenter_id = wc.id
                     JOIN res_company rc ON wc.company_id = rc.id 
                     WHERE rc.name IN ('AKUA Fulfillment v2')
                       AND wc.active = true) AS emp_count,
                       
                    -- UPDATED FOR ODOO 19: Summing capacities from mrp_workcenter_capacity
                    (SELECT COALESCE(SUM(wcc.capacity), 0)
                     FROM mrp_workcenter_capacity wcc
                     JOIN mrp_workcenter wc ON wcc.workcenter_id = wc.id
                     JOIN res_company rc ON wc.company_id = rc.id
                     WHERE rc.name IN ('AKUA Fulfillment v2')
                       AND wc.active = true) AS facility_daily_capacity,
                       
                    SUM(CASE WHEN wo.state = 'progress' THEN (wo.duration_expected / 60.0) ELSE 0 END) AS on_floor,
                    SUM(CASE WHEN wo.state = 'blocked' THEN (wo.duration_expected / 60.0) ELSE 0 END) AS on_hold,
                    SUM(CASE WHEN wo.state = 'ready' THEN (wo.duration_expected / 60.0) ELSE 0 END) AS new_demand,
                    
                    (SELECT SUM(
                        -- A. Duration in Hours
                        (mwp.duration / 60.0) 
                        * -- B. Rate Selection
                        CASE 
                            -- Priority 1: Use the 'employee_cost' column directly from the productivity table
                            WHEN mwp.employee_cost IS NOT NULL AND mwp.employee_cost > 0 THEN mwp.employee_cost
                            -- Priority 2: Fallback to Workcenter Cost
                            ELSE COALESCE(wc.employee_costs_hour, 0)
                        END
                     )
                     FROM mrp_workcenter_productivity mwp
                     JOIN mrp_workorder sub_wo ON mwp.workorder_id = sub_wo.id
                     JOIN mrp_production sub_mp ON sub_wo.production_id = sub_mp.id
                     JOIN mrp_workcenter wc ON mwp.workcenter_id = wc.id
                     JOIN res_company rc ON wc.company_id = rc.id
                     WHERE rc.name IN ('AKUA Fulfillment v2') 
                       AND sub_mp.date_start::date BETWEEN '2026-01-30' AND '2026-12-31'
                    ) AS actual_cost_total,
                    rc.name AS company_name
                FROM mrp_workorder wo
                JOIN mrp_workcenter wc ON wo.workcenter_id = wc.id
                JOIN res_company rc ON wc.company_id = rc.id
                JOIN mrp_production mp ON wo.production_id = mp.id
                WHERE rc.name IN ('AKUA Fulfillment v2')
                  AND mp.date_start::date BETWEEN '2026-01-30' AND '2026-12-31'
                  AND wo.state NOT IN ('done', 'cancel')      
                GROUP BY rc.name
            )
            SELECT 
                company_name AS "Company",
                emp_count AS "Employee Count",
                ROUND(on_floor::numeric, 2) AS "On Floor Demand",
                ROUND(on_hold::numeric, 2) AS "On Hold Demand",
                ROUND(new_demand::numeric, 2) AS "New Demand",
                -- Total Capacity
                (facility_daily_capacity) AS "Total Capacity",
                -- Excess Capacity
                ROUND(
                    ((facility_daily_capacity) - (on_floor + new_demand))::numeric, 
                2) AS "Excess Capacity",
                -- Excess Labor Cost
                ROUND(COALESCE(actual_cost_total, 0)::numeric, 2) AS "Excess Labor Cost",
                working_days AS "Working days left"
            FROM Raw_Data;
        """
        params = []

        params.extend(facility_params)
        params.extend(facility_params)
        params.extend(facility_params)
        params.extend(sub_date_params)
        params.extend(facility_params)
        params.extend(main_date_params)

        # self.env.cr.execute(query, tuple(params))
        # result = self.env.cr.dictfetchone()
        #
        # return result
        self.env.cr.execute(query, tuple(params))
        result = self.env.cr.dictfetchone() or {}

        key_map = {
            'on_floor_demand': 'On Floor Demand',
            'on_hold_demand': 'On Hold Demand',
            'new_demand': 'New Demand',
            'total_capacity': 'Total Capacity',
            'excess_capacity': 'Excess Capacity',
            'excess_labor_cost': 'Excess Labor Cost',
            'working_days_left': 'Working days left',
            'employee_count': 'Employee Count',
        }

        return {k: result.get(v, 0) for k, v in key_map.items()}
