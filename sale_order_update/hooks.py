from odoo import api, SUPERUSER_ID


def post_init_hook(env):
    template = env.ref('sale.email_template_edi_sale', raise_if_not_found=False)
    if template:
        template.write({
            'name': 'Sale Order Confirmation Email'
        })
