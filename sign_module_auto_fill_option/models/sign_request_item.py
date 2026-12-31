# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.tools import format_date
from datetime import date, datetime

class SignRequestItem(models.Model):
    _inherit = 'sign.request.item'

    record_model_id = fields.Many2one('ir.model', string="Record Model")
    record_id = fields.Char(string="Record ID")

    def _get_auto_field_value(self, item_type):
        """Override to support custom dot-notation path traversal for auto-filling and float formatting."""
        # Call super for default Odoo 19 behavior if there's no custom logic
        auto_value = super()._get_auto_field_value(item_type)

        self.ensure_one()
        item_type_sudo = self.env['sign.item.type'].sudo().browse(item_type['id'])
        if item_type_sudo.item_type == 'checkbox':
            record = None
            if item_type_sudo.model_id.model == 'res.partner':
                record = self.partner_id
            else:
                record = self.sign_request_id.reference_doc
                if not record:
                    if self.record_model_id and self.record_id:
                        try:
                            record = self.env[self.record_model_id.model].sudo().browse(int(self.record_id)).exists()
                        except (ValueError, KeyError):
                            record = False
            if record and record._name == item_type_sudo.model_id.model and item_type_sudo.auto_field:
                try:
                    val_list = record.mapped(item_type_sudo.auto_field)
                    val = val_list[0] if val_list else False
                except Exception:
                    val = False

                field_name = item_type_sudo.auto_field
                model = self.env[item_type_sudo.model_id.model]
                field = model._fields.get(field_name)

                if field and field.type == 'boolean':
                    return "on" if val else "off"
                elif field and field.type == 'many2one':
                    if not val:
                        return "off"
                    comp_val = item_type_sudo.auto_field_selection_value or ""
                    if str(val.id) == comp_val or val.display_name == comp_val or (hasattr(val, 'name') and val.name == comp_val):
                        return "on"
                    else:
                        return "off"
                else:
                    if not val:
                        return "off"
                    comp_val = item_type_sudo.auto_field_selection_value or ""
                    if str(val) == comp_val:
                        return "on"
                    else:
                        return "off"
            return "off"

        if item_type_sudo.auto_field and item_type_sudo.model_id:
            field_name = item_type_sudo.auto_field
            model = self.env[item_type_sudo.model_id.model]
            field = model._fields.get(field_name)
            if field and field.type in ('float', 'monetary'):
                item_type_sudo.auto_field_is_float = True

                if auto_value not in (False, None, ''):
                    try:
                        float_val = float(str(auto_value).replace(',', ''))
                        if item_type_sudo.auto_field_is_days:
                            if float_val.is_integer():
                                auto_value = str(int(float_val))
                            else:
                                auto_value = str(float_val)
                        else:
                            auto_value = "{:,.2f}".format(float_val)
                    except (ValueError, TypeError):
                        pass
                else:
                    if item_type_sudo.auto_field_is_days:
                        auto_value = '0'
                    else:
                        auto_value = '0.00'
            elif field and field.type in ('date', 'datetime'):
                if auto_value not in (False, None, ''):
                    try:
                        date_val = fields.Date.to_date(auto_value)
                        if date_val:
                            auto_value = date_val.strftime('%m-%d-%Y')
                    except (ValueError, TypeError):
                        pass

        # # Check if we should use auto_field_custom
        # if item_type_sudo.auto_field_custom:
        #     print("self.sign_request_id.reference_doc", self.sign_request_id.reference_doc)
        #     linked_record = self.sign_request_id.reference_doc
        #     # Attempt fallback to template's lead_id or old module's custom fields if reference_doc is not set
        #
        #     if not linked_record:
        #         if self.sign_request_id.template_id.lead_id:
        #             linked_record = self.sign_request_id.template_id.lead_id
        #         elif self.record_model_id and self.record_id:
        #             try:
        #                 linked_record = self.env[self.record_model_id.model].sudo().browse(int(self.record_id)).exists()
        #             except (ValueError, KeyError):
        #                 linked_record = False
        #
        #
        #     if linked_record:
        #         field_path = item_type_sudo.auto_field_custom
        #         value = linked_record
        #         print("valueeeeeeeeeeeeeee", value)
        #         for field in field_path.split('.'):
        #             if not value:
        #                 value = False
        #                 break
        #             value = getattr(value, field, False)
        #
        #         # Determine lang code
        #         lang_code = None
        #         if hasattr(linked_record, 'partner_id') and linked_record.partner_id.lang:
        #             lang_code = linked_record.partner_id.lang
        #         elif hasattr(linked_record, 'lang') and linked_record.lang:
        #             lang_code = linked_record.lang
        #         elif self.partner_id and self.partner_id.lang:
        #             lang_code = self.partner_id.lang
        #
        #         # Formatter
        #         if isinstance(value, models.BaseModel):
        #             auto_value = value.display_name
        #         elif isinstance(value, (date, datetime)):
        #             auto_value = value.strftime('%m-%d-%Y')
        #         elif isinstance(value, (list, tuple)) or (hasattr(value, '__iter__') and not isinstance(value, str)):
        #             # One2many or Many2many
        #             auto_value = ', '.join(v.display_name for v in value) if value else ''
        #         elif isinstance(value, float) or item_type_sudo.auto_field_is_float:
        #             float_val = value if isinstance(value, (int, float)) else 0.0
        #             auto_value = "{:,.2f}".format(float_val)
        #         else:
        #             auto_value = str(value) if value is not False and value is not None else ''
        #
        #

        return auto_value
