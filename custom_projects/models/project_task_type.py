# -*- coding: utf-8 -*-
from odoo import fields, models, api


class ProjectTaskType(models.Model):
    _inherit = 'project.task.type'

    for_custom_projects = fields.Boolean()