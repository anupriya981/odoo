# -*- coding: utf-8 -*-
from odoo import models, fields,api,_


class ProjectProject(models.Model):
    _inherit = 'project.project'

    crm_lead_id = fields.Many2one('crm.lead', string='Related CRM Lead',
                                  index = True, copy = False,ondelete='cascade')