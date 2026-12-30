from odoo import fields, models


class CrmTeam(models.Model):
    _inherit = "crm.team"

    leader_id = fields.Many2one('res.users', string='Engagement Partner')
