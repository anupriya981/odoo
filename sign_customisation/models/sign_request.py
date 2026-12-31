from odoo import api, fields, models
import logging

_logger = logging.getLogger(__name__)

class SignRequest(models.Model):
    _inherit = 'sign.request'

    loan_number = fields.Char(string='Lease Number',readonly=1)
    client_id = fields.Many2one('res.partner', string='Borrower',readonly=1)
    is_lease_sign =  fields.Boolean('Lease Sign Document', compute = '_compute_is_lease_sign')


    @api.depends('reference_doc','reference')
    def _compute_is_lease_sign(self):
        _logger.info("Running _compute_loan_info for sign requests")
        for request in self:
            if request.reference_doc and request.reference_doc._name == 'dev.loan.loan':
                request.is_lease_sign = True
                loan = request.reference_doc
                request.loan_number = loan.loan_number
                request.client_id = loan.client_id
            else:
                request.is_lease_sign = False
                request.loan_number = False
                request.client_id = False
