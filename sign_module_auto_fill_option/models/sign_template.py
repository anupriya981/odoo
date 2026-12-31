# -*- coding: utf-8 -*-
from odoo import _, api, models, fields, Command
from odoo.exceptions import ValidationError
from odoo.http import request


class SignTemplate(models.Model):
    _inherit = 'sign.template'

    record_model_id = fields.Many2one('ir.model', string="Record Model")
    record_id = fields.Char(string="Record ID")
    lead_id = fields.Many2one('crm.lead', string="Related Opportunity")