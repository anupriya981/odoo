from odoo import models, api
import logging

_logger = logging.getLogger(__name__)

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            lead_id = vals.get('opportunity_id')
            if lead_id:
                lead = self.env['crm.lead'].browse(lead_id)
                if lead.exists():
                    if not lead.quote_base_number:
                        base_number = self.env['ir.sequence'].with_company(lead.company_id).next_by_code('crm.opportunity.quote.base')

                        if not base_number:
                            main_company = self.env.ref('base.main_company')
                            base_number = self.env['ir.sequence'].with_company(main_company).next_by_code('crm.opportunity.quote.base')

                        lead.write({
                            'quote_base_number': base_number,
                            'quote_count': 0,
                        })
                    quote_count = lead.quote_count + 1
                    lead.write({'quote_count': quote_count})

                    if quote_count == 1:
                        custom_name = lead.quote_base_number
                    else:
                        custom_name = f"{lead.quote_base_number}/{str(quote_count - 1).zfill(3)}"

                    vals['name'] = custom_name
                    _logger.info(f"Generated custom quote name: {vals['name']}")

            if not vals.get('name'):
                vals['name'] = self.env['ir.sequence'].next_by_code('crm.sale.order') or '/'
                _logger.info(f"Fallback name assigned: {vals['name']}")

        return super(SaleOrder, self).create(vals)