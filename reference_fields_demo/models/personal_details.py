# -*- coding: utf-8 -*-

from odoo import fields, models


class PersonalDetails(models.Model):
    _name = 'personal.details'
    _description = 'Personal Details'

    name = fields.Char(
        string='Name',
        required=True,
        help="Enter the full name of the person."
    )

    age = fields.Integer(
        string='Age',
        help="Enter the age."
    )

    gender = fields.Selection(
        [
            ('male', 'Male'),
            ('female', 'Female'),
            ('other', 'Other')
        ],
        string='Gender'
    )

    email = fields.Char(string='Email')
    phone = fields.Char(string='Phone')

    # Reference Field (Base)
    reference = fields.Reference(
        selection=[
            ('res.partner', 'Partner'),
            ('sale.order', 'Sales Order'),
            ('purchase.order', 'Purchase Order'),
        ],
        string="Related Document",
        help="Link this ticket to a business document."

    )

    # Another Reference Example
    document_reference = fields.Reference(
        selection=[
            ('res.partner', 'Partner'),
            ('res.users', 'User'),
            ('product.product', 'Product')
        ],
        string="Document Reference"
    )

    # Dynamic Reference Fields
    m2o_reference_model = fields.Char(
        string='Reference Model',
        help="Technical model name (example: sale.order)"
    )

    m2o_reference_id = fields.Many2oneReference(
        string='Related Record',
        model_field='m2o_reference_model'
    )

    status = fields.Selection(
        [
            ('draft', 'Draft'),
            ('confirmed', 'Confirmed'),
            ('done', 'Done')
        ],
        default='draft',
        string="Status"
    )

    notes = fields.Text(string="Notes")

    active = fields.Boolean(default=True)
