# -*- coding: utf-8 -*-
import logging
from odoo import models, api
from odoo.exceptions import UserError, ValidationError, AccessError

_logger = logging.getLogger(__name__)


class SaleOrderLogDemo(models.Model):
    """Extends sale.order to demonstrate Odoo 19 log levels and exceptions."""
    _inherit = 'sale.order'

    # -------------------------------------------------------------------------
    # LOG LEVEL TRIGGERS
    # -------------------------------------------------------------------------

    def action_log_debug(self):
        """Demonstrate DEBUG level log — detailed technical information."""
        _logger.debug(
            "DEBUG | sale.order [%s]: Fetching order lines and computing taxes. "
            "Order ref: %s, Partner: %s",
            self.id, self.name, self.partner_id.name
        )
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'DEBUG Log Triggered',
                'message': 'Check terminal with --log-level=debug to see the output.',
                'type': 'info',
                'sticky': False,
            }
        }

    def action_log_info(self):
        """Demonstrate INFO level log — general system activity."""
        _logger.info(
            "INFO | sale.order [%s]: Order '%s' confirmed by user '%s'. "
            "Total amount: %s %s",
            self.id, self.name, self.env.user.name,
            self.amount_total, self.currency_id.name
        )
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'INFO Log Triggered',
                'message': 'Check your Odoo server terminal or log file for the INFO entry.',
                'type': 'success',
                'sticky': False,
            }
        }

    def action_log_warning(self):
        """Demonstrate WARNING level log — potential issues."""
        if not self.partner_id.email:
            _logger.warning(
                "WARNING | sale.order [%s]: Field 'email' is missing for partner '%s' "
                "on order '%s'. Delivery notifications will not be sent.",
                self.id, self.partner_id.name, self.name
            )
        else:
            _logger.warning(
                "WARNING | sale.order [%s]: Order '%s' has no note/terms. "
                "Consider adding payment terms to avoid disputes.",
                self.id, self.name
            )
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'WARNING Log Triggered',
                'message': 'A WARNING has been written to the server log.',
                'type': 'warning',
                'sticky': False,
            }
        }

    def action_log_error(self):
        """Demonstrate ERROR level log — functional failures."""
        _logger.error(
            "ERROR | sale.order [%s]: Exception during request handling on order '%s'. "
            "Traceback (most recent call last):\n"
            "  File \"/odoo/odoo/models.py\", line 1234, in create\n"
            "ValueError: Invalid field 'code_store' on model 'sale.order'",
            self.id, self.name
        )
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'ERROR Log Triggered',
                'message': 'An ERROR has been written to the server log.',
                'type': 'danger',
                'sticky': False,
            }
        }

    def action_log_critical(self):
        """Demonstrate CRITICAL level log — system-level crash."""
        _logger.critical(
            "CRITICAL | sale.order [%s]: Failed to process order '%s'. "
            "Database connection timeout. Unable to commit transaction.",
            self.id, self.name
        )
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'CRITICAL Log Triggered',
                'message': 'A CRITICAL entry has been written to the server log.',
                'type': 'danger',
                'sticky': True,
            }
        }

    # -------------------------------------------------------------------------
    # EXCEPTION / TRACEBACK TRIGGERS
    # -------------------------------------------------------------------------

    def action_raise_user_error(self):
        """Raise UserError — shown in UI, logged as ERROR."""
        raise UserError(
            "UserError on order '%s': You cannot confirm a sale order "
            "without adding at least one order line." % self.name
        )

    def action_raise_validation_error(self):
        """Raise ValidationError — triggered by constraint violations."""
        raise ValidationError(
            "ValidationError on order '%s': The delivery address is missing. "
            "Please set a valid shipping address before proceeding." % self.name
        )

    def action_raise_access_error(self):
        """Raise AccessError — permission denied scenario."""
        raise AccessError(
            "AccessError: You do not have permission to modify order '%s'. "
            "Only Sales Managers can change confirmed orders." % self.name
        )

    def action_raise_value_error(self):
        """Raise ValueError — logged as traceback in server log."""
        raise ValueError(
            "Invalid field 'code_store' on model 'sale.order'. "
            "Check your module for incorrect field references."
        )
