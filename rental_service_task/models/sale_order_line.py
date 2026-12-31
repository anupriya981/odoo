# -*- coding: utf-8 -*-
from odoo import api, Command, fields, models

class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    def write(self, vals):
        res = super(SaleOrderLine, self).write(vals)
        if 'rental_pickable_lot_ids' in vals:
            for line in self:
                if line.order_id.state == 'sale' and line.is_rental:
                    line._create_rental_service_tasks()
        return res

    @api.model_create_multi
    def create(self, vals_list):
        lines = super(SaleOrderLine, self).create(vals_list)
        for line in lines:
            if line.rental_pickable_lot_ids and line.order_id.state == 'sale' and line.is_rental:
                line._create_rental_service_tasks()
        return lines

    def _create_rental_service_tasks(self):
        self.ensure_one()
        if not self.rental_pickable_lot_ids:
            return

        tag = self.env['project.tags'].sudo().search([('name', '=ilike', 'On Rent')], limit=1)
        if not tag:
            tag = self.env['project.tags'].create({'name': 'On Rent'})

        worksheet_template = self.env['worksheet.template'].search([('name', 'ilike', 'On rent')], limit=1)
        project = self.env['project.project'].search([
            ('is_fsm', '=', True), 
            ('company_id', '=', self.company_id.id),
            ('name', '=ilike', 'Lot Service%')
        ], limit=1)
        if not project:
            project = self.env['project.project'].sudo().create({
                'name': 'Lot Service',
                'is_fsm': True,
                'company_id': self.company_id.id,
            })


        for lot in self.rental_pickable_lot_ids:
            task_name = f"Prepare Unit for Rent - {lot.name}"
            # Check if task already exists
            existing_task = self.env['project.task'].search([
                ('related_rental_line_id', '=', self.id),
                ('name', '=', task_name),
                ('company_id', '=', self.company_id.id)
            ], limit=1)

            if not existing_task:
                task_vals = {
                    'name': task_name,
                    'company_id': self.company_id.id,
                    'related_rental_line_id': self.id,
                    'rental_order_id': self.order_id.id,
                    'partner_id': self.order_id.partner_id.id,
                    'is_fsm': True,
                    'project_id': project.id if project else False,
                    'tag_ids': [Command.link(tag.id)],
                }
                
                # Explicity set initial stage based on project configuration
                if project and project.type_ids:
                    first_stage = project.type_ids.sorted('sequence')[0]
                    task_vals['stage_id'] = first_stage.id
                
                # Assign user if present on warehouse
                if self.warehouse_id and hasattr(self.warehouse_id, 'assigned_user') and self.warehouse_id.assigned_user:
                    task_vals['user_ids'] = [Command.set([self.warehouse_id.assigned_user.id])]
                    
                if worksheet_template:
                    task_vals['worksheet_template_id'] = worksheet_template.id
                
                self.env['project.task'].sudo().create(task_vals)
