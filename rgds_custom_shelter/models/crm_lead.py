# -*- coding: utf-8 -*-

from odoo import models, fields, api


class CrmLead(models.Model):
    _inherit = "crm.lead"

    project_description = fields.Char()
    project_valuation = fields.Char()
    payment_terms = fields.Selection([
        ('50/40/10', '50/40/10'),
        ('%_completion', '% Completion'),
        ('other', 'Other')
    ])
    custom_street = fields.Char()
    custom_city = fields.Char()
    custom_state = fields.Char()
    custom_zip_code = fields.Char()

    # COI
    coi_file = fields.Binary("COI")
    coi_filename = fields.Char()
    coi_date_submitted = fields.Date("Date Submitted")

    # Product Data Sheet
    product_data_sheet = fields.Binary("Product Data Sheet")
    product_data_sheet_filename = fields.Char()
    product_data_sheet_date = fields.Date("Date Submitted")

    # OCIP & CCIP
    ocip_ccip = fields.Char("OCIP & CCIP")

    # Shop Drawing
    shop_drawing = fields.Binary("Shop Drawing")
    shop_drawing_filename = fields.Char()
    shop_drawing_date = fields.Date("Date Submitted")

    # Special Inspections
    special_inspections = fields.Binary("Special Inspections")
    special_inspections_filename = fields.Char()
    special_inspections_date = fields.Date("Date Submitted")

    # Soil Investigation
    soil_investigation = fields.Binary("Soil Investigation")
    soil_investigation_filename = fields.Char()
    soil_investigation_date = fields.Date("Date Submitted")

    # Compaction Test
    compaction_test = fields.Binary("Compaction Test")
    compaction_test_filename = fields.Char()
    compaction_test_date = fields.Date("Date Submitted")

    custom_name = fields.Char("Name")
    custom_phone = fields.Char("Phone")
    custom_email = fields.Char("Email")

    is_custom_build = fields.Boolean(compute='_compute_is_custom_build', store=True)

    @api.depends('opportunity_type_new')
    def _compute_is_custom_build(self):
        for lead in self:
            lead.is_custom_build = lead.opportunity_type_new and lead.opportunity_type_new.opportunity_name == (self.env.ref('commission_plan.type_custom_build').opportunity_name)


    @api.onchange(
        'coi_file',
        'product_data_sheet',
        'shop_drawing',
        'special_inspections',
        'soil_investigation',
        'compaction_test'
    )
    def _onchange_document_files(self):

        today = fields.Date.today()

        if self.coi_file and not self.coi_date_submitted:
            self.coi_date_submitted = today

        if self.product_data_sheet and not self.product_data_sheet_date:
            self.product_data_sheet_date = today

        if self.shop_drawing and not self.shop_drawing_date:
            self.shop_drawing_date = today

        if self.special_inspections and not self.special_inspections_date:
            self.special_inspections_date = today

        if self.soil_investigation and not self.soil_investigation_date:
            self.soil_investigation_date = today

        if self.compaction_test and not self.compaction_test_date:
            self.compaction_test_date = today