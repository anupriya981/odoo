# -*- coding: utf-8 -*-

from odoo import fields, models


class HrEmployee(models.Model):
    _inherit = "hr.employee"

    registration_number = fields.Char(string="Registration Number of the Employee")
