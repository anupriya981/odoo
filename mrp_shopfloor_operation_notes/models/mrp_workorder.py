from odoo import models

class MrpWorkorder(models.Model):
    _inherit = 'mrp.workorder'

    def action_log_note(self):
        self.ensure_one()
        operation_name = self.operation_id.name if self.operation_id else self.name

        self.production_id.write({
            'log_note': "%s\n[%s] " % (self.production_id.log_note or '', operation_name),
        })
        return super().action_log_note()
