import uuid
from odoo import models

class ReferenceMixin(models.AbstractModel):
    _name = 'reference.mixin'
    _description = 'Reference Generator Mixin'

    def _generate_reference(self, prefix="REF"):
        return f"{prefix}-{str(uuid.uuid4())[:8].upper()}"
