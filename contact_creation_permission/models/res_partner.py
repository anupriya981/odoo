from odoo import models, fields, api

class ResPartner(models.Model):
    _inherit = 'res.partner'

    @api.model
    def default_get(self, fields_list):
        print('KKKK')
        defaults = super(ResPartner, self).default_get(fields_list)

        if not self.env.user.has_group('contact_creation_permission.group_create_company_contact'):
            print('kkkk111')
            defaults['company_type'] = 'person'
            defaults['user_has_group_create_company_contact'] = False
        else:
            defaults['user_has_group_create_company_contact'] = True

        return defaults

    user_has_group_create_company_contact = fields.Boolean(
        string="Has group create company contact",
        store=False,
    )
