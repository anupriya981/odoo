# -*- coding: utf-8 -*-

from odoo import api, fields, models


class CustomModel(models.Model):
    """Custom Model to demonstrate Sequence Number generation in Odoo 19.

    When a new record is created, the 'name' field is automatically populated
    with the next value from the 'custom.model' ir.sequence, e.g. CUST/2026/00001.
    """

    _name = 'custom.model'
    _description = 'Custom Model with Sequence'
    _order = 'name desc'

    name = fields.Char(
        string='Reference',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: 'New',
        help='Auto-generated sequence reference (e.g. CUST/2026/00001).',
    )
    description = fields.Text(string='Description')
    state = fields.Selection(
        selection=[
            ('draft', 'Draft'),
            ('confirmed', 'Confirmed'),
            ('cancelled', 'Cancelled'),
        ],
        string='Status',
        default='draft',
        tracking=True,
    )

    @api.model_create_multi
    def create(self, vals_list):
        """Override create() to assign the next sequence number to each new record.

        Calls ir.sequence.next_by_code('custom.model') which reads the sequence
        defined in data/sequence_data.xml and increments its counter.
        """
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = (
                    self.env['ir.sequence'].next_by_code('custom.model') or 'New'
                )
        return super().create(vals_list)

    def action_confirm(self):
        """Move the record to the Confirmed state."""
        self.write({'state': 'confirmed'})

    def action_cancel(self):
        """Move the record to the Cancelled state."""
        self.write({'state': 'cancelled'})

    def action_reset_draft(self):
        """Reset the record back to Draft state."""
        self.write({'state': 'draft'})

