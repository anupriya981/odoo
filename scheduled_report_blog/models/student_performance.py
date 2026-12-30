# -*- coding: utf-8 -*-
from odoo import _,api, fields, models
import base64

class StudentPerformance(models.Model):
   _name = 'student.performance'

   student_id = fields.Many2one('res.partner', 'Student', domain='[("education_role", "=", "student")]')
   performance = fields.Float(string="Performance")

   hour_rate = fields.Monetary(string="Hour Rate", required=True)
   hours = fields.Float(string="Hours", required=True, default=1.0)
   total_rent = fields.Monetary(string='Total Rent', compute='_compute_total_rent')
   currency_id = fields.Many2one('res.currency', string='Currency',
                                 default=lambda self: self.env.company.currency_id)
   quantity=fields.Integer(string="quantity")
   unit_price=fields.Integer(string="Unit Price")
   total_price = fields.Float(string="Total Price")

   start_date = fields.Datetime(string="Start Date")
   end_date = fields.Datetime(string="End Date")
   model_id  = fields.One2many('permanent.model', 'name', string="Model")
   # @api.depends('quantity', 'unit_price')
   # def _compute_total_price(self):
   #    for record in self:
   #       record.total_price = record.quantity * record.unit_price

   def arguments(self):
      return ['hour_rate', 'hours']


   @api.depends(lambda self: self.arguments())
   def _compute_total_rent(self):
      for record in self:
         record.total_rent = record.hour_rate * record.hours
         print('=======================---------------',record.total_rent)

   # @api.onchange('currency_id')
   # def _onchange_vehicle(self):
   #    self.name = "Rental Order for %s" % self.currency_id.name

   @api.onchange('quantity', 'unit_price')
   def _onchange_quantity_unit_price(self):
      for record in self:
         if record.quantity and record.unit_price:
            record.total_price = record.quantity * record.unit_price
         else:
            record.total_price = 0.0

   @api.onchange('start_date', 'end_date')
   def _onchange_dates(self):
      if self.start_date and self.end_date and self.start_date > self.end_date:
         self.end_date = False
         return {
            'warning': {
               'title': "Invalid Date Range",
               'message': "End Date cannot be earlier than Start Date."
            }
         }




