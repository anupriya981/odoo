from odoo import models

class CrmLead(models.Model):
    _inherit = 'crm.lead'

    def _action_send_lost_opportunity_email(self):
        print('lost opportunity email')
        for lead in self:
            user = self.env['res.users'].search([('name', '=', 'Eric Rienbolt')], limit=1)
            print(user)
            if user:
                template = self.env.ref('lost_opportunity_notifier.email_template_lost_opportunity')
                print(template)
                if template:
                    ctx = {'recipient': user, 'object': lead}
                    template.with_context(ctx).send_mail(lead.id)
