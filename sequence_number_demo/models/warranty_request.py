from odoo import api, fields, models, _
from odoo.exceptions import UserError


class WarrantyRequest(models.Model):
    _name = 'warranty.request'
    _description = 'Warranty Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    partner_id = fields.Many2one('res.partner', string='Customer', required=True)
    date = fields.Date(string='Date', default=fields.Date.context_today)
    name = fields.Char(string="Sequence Number", readonly=True, required=True, copy=False,
                       default=lambda self: _('New'))
    state = fields.Selection(
        [('draft', 'Draft'), ('to_approve', 'To Approve'),
         ('approved', 'Approved'), ('cancelled', 'Cancelled')],
        string='Status', default='draft', tracking=True)
    warranty_period = fields.Selection(
        [('3months', '3 Months'), ('6month', '6 Months'),
         ('1year', '1 Year')],
        string='Warranty Period', default='3months')
    warranty_expire_date = fields.Date(string="Expiry Date")
    warranty_line_ids = fields.One2many('warranty.request.line', 'warranty_id')
    description = fields.Html(string='Description')

def action_confirm(self):
    if self.state != 'manager_approval' and self.amount_total > 10000:
        self.state = 'manager_approval'
        return

    return super().action_confirm()