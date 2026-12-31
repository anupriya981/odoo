# -*- coding: utf-8 -*-
from odoo import models, fields


class AccountAccount(models.Model):
    _inherit = 'account.account'

    signature = fields.Binary('Upload Signature', copy=False, attachment=True)