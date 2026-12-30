# -*- coding: utf-8 -*-
import logging
from odoo import models, api, fields

_logger = logging.getLogger(__name__)

class DebugLogDemo(models.Model):
    _name = 'debug.log.demo'
    _description = 'Debug Log Demo Model'

    name = fields.Char(string="Description", default="Trigger Log Events")

    def trigger_info_log(self):
        _logger.info("This is an INFO log generated from Debug Log Demo module.")
        return True

    def trigger_debug_log(self):
        _logger.debug("This is a DEBUG log generated from Debug Log Demo module.")
        _logger.debug("To see this message, Odoo must be started with --log-level=debug or debug_sql.")
        return True

    def trigger_warning_log(self):
        _logger.warning("This is a WARNING log generated from Debug Log Demo module.")
        return True

    def trigger_error_log(self):
        _logger.error("This is an ERROR log generated from Debug Log Demo module.")
        return True

    def trigger_critical_log(self):
        _logger.critical("This is a CRITICAL log generated from Debug Log Demo module.")
        return True

    def trigger_sql_log(self):
        _logger.info("Executing a SQL query to demonstrate SQL logging.")
        self.env.cr.execute("SELECT id, name FROM res_users LIMIT 5")
        result = self.env.cr.fetchall()
        _logger.info("SQL Query executed successfully. Check terminal with --log-level=debug_sql to see the query.")
        return True

    def trigger_user_error(self):
        from odoo.exceptions import UserError
        raise UserError("This is a UserError triggered for testing purposes.")

    def trigger_validation_error(self):
        from odoo.exceptions import ValidationError
        raise ValidationError("This is a ValidationError triggered for testing purposes.")

    def trigger_access_error(self):
        from odoo.exceptions import AccessError
        raise AccessError("This is an AccessError triggered for testing purposes.")

    def trigger_value_error(self):
        raise ValueError("This is a ValueError triggered for testing purposes.")
