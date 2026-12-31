# -*- coding: utf-8 -*-

from odoo import models, fields

class SignRequest(models.Model):
    _inherit = 'sign.request'

    record_model_id = fields.Many2one('ir.model')
    record_id = fields.Char()
