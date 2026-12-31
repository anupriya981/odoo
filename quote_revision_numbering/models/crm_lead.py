from odoo import models, fields

class CrmLead(models.Model):
    _inherit = 'crm.lead'

    quote_base_number = fields.Char(string="Quote Base Number", copy=False)
    quote_count = fields.Integer(string="Quote Counter", default=0, copy=False)

    def action_rental_quotations_new(self):
        if not self.partner_id:
            return self.env["ir.actions.actions"]._for_xml_id("sale_renting_crm.crm_lead_to_rental_action")

        action = self.action_new_rental_quotation()
        action_context = action.get("context", {})
        action_context.update({'from_crm_opportunity': True})
        action['context'] = action_context

        return action
