# -*- coding: utf-8 -*-

from odoo import models, fields, api


class HolidayData(models.Model):
    _name = 'holiday.data'
    _description = 'Holiday Data'

    name = fields.Date(string='DateID')
    date_year = fields.Char(string='DateYear')
    date_month = fields.Integer(string="DateMonth")
    date_day = fields.Integer(string="DateDay")
    weekday_id = fields.Char(string="WeekdayID")
    weekday_name = fields.Char(string="WeekdayName")
    month_long_name = fields.Char(string="MonthLongName")
    day_of_the_year = fields.Integer(string="DayOfTheYear")
    quarter_iD = fields.Integer(string="QuarterID")
    first_day_of_month = fields.Date(string="FirstDayOfMonth")
    last_day_of_month = fields.Date(string="LastDayOfMonth")
    holiday = fields.Integer(string="Holiday")
    half_day_holiday = fields.Integer(string="HalfDayHoliday")
    early_out_two_hour = fields.Integer(string="EarlyOutTwoHour")
