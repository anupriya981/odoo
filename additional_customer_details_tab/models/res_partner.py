# -*- coding: utf-8 -*-

from odoo import models, fields, api,_

class ResPartner(models.Model):
    _inherit = 'res.partner'

    location_type = fields.Selection([
               ('plant', 'Plant'),
               ('office', 'Office'),('office', 'Office'), ('global corporate headquarters', 'Global Corporate Headquarters'), ('other', 'Other')
          ], string='Location Type')
    company_description = fields.Char(string='Company Description')
    annual_revenue = fields.Float(string='Annual Revenue')
    industry = fields.Selection([
               ('chemicals', 'Chemicals'),
               ('chemical processing', 'Chemical Processing'), ('civil engineering', 'Civil Engineering'), ('construction', 'Construction'), ('defense & space', 'Defense & Space'), ('drilling contractors', 'Drilling Contractors'), ('electrical/electronic manufacturing', 'Electrical/Electronic Manufacturing'), ('engineering procurement and construction','Engineering Procurement and Construction'), ('federal government', 'Federal Government'), ('natural gas','Natural Gas'), ('oil & energy', 'Oil & Energy'), ('other', 'Other')
          ], string='Industry')
    sic_code = fields.Selection([
               ('1311 - crude petroleum and natural gas', '1311 - Crude Petroleum and Natural Gas'),
               ('1321 - natural gas liquids', '1321 - Natural Gas Liquids'), ('1381 - drilling oil and gas wells', '1381 - Drilling Oil and Gas Wells'), ('1382 - oil and gas field exploration services', '1382 - Oil and Gas Field Exploration Services'), ('1389 - oil and gas field services, not elsewhere classified', '1389 - Oil and Gas Field Services, Not Elsewhere Classified'), ('2813 - industrial gases', '2813 - Industrial Gases'), ('2819 - industrial inorganic chemicals', '2819 - Industrial Inorganic Chemicals'), ('2821 - plastic materials, elastomers & resins', '2821 - Plastic Materials, Elastomers & Resins'), ('2865 - cyclic organic crudes & intermediates, organic dyes and pigments', '2865 - Cyclic Organic Crudes & Intermediates, Organic Dyes and Pigments'),
               ('2869 - industrial organic chemical', '2869 - Industrial Organic Chemical'), ('2873 - nitrogenous fertilizers', '2873 - Nitrogenous Fertilizers'), ('4922 - natural gas transmission', '4922 - Natural Gas Transmission'), ('4923 - natural gas transmission and distribution', '4923 - Natural Gas Transmission and Distribution'), ('4924 - natural gas distribution', '4924 - Natural Gas Distribution'), ('5169 - chemicals & allied products', '5169 - Chemicals & Allied Products'), ('5171 - petroleum bulk stations and terminals', '5171 - Petroleum Bulk Stations and Terminals'), ('5172 - petroleum and petroleum products wholesalers other/unknown', '5172 - Petroleum and Petroleum Products Wholesalers Other/Unknown')
          ], string='SIC Code')
    segment = fields.Char(string='Segment')
    iir_plant_code = fields.Char(string='IIR Plant Code')
    number_of_employees = fields.Float(string='Number Of Employees')
    territory = fields.Selection([('canada', 'Canada'), ('global accounts', 'Global Accounts'), ('gulf coast - east', 'Gulf Coast - East'), ('gulf coast - west', 'Gulf Coast - West'), ('gulf coast', 'Gulf Coast'), ('international', 'International'), ('louisiana', 'Louisiana'), ('offshore', 'Offshore'), ('US central', 'US Central'), ('US northeast', 'US Northeast'), ('US pacific', 'US Pacific'), ('US southeast', 'US Southeast')], string='Territory')
    location = fields.Selection([('onshore', 'Onshore'), ('offshore', 'Offshore'), ('both', 'Both')])
    sage_customerno = fields.Char(string="Sage Customer No")
