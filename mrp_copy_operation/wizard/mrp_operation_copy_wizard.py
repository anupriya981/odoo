from odoo import Command, api, fields, models
from odoo.exceptions import UserError


class MrpOperationCopyWizard(models.TransientModel):
    _name = "mrp.operation.copy.wizard"
    _description = "Copy Operations to Multiple BoMs"

    source_bom_id = fields.Many2one("mrp.bom", string="Source BoM", required=True)
    operation_ids = fields.Many2many(
        "mrp.routing.workcenter",
        string="Operations",
        domain="[('bom_id', '=', source_bom_id)]",
        compute="_compute_operation_ids",
        store=True,
        readonly=False,
    )
    target_bom_ids = fields.Many2many("mrp.bom", string="Target BoMs", required=True)

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        if self.env.context.get("active_model") == "mrp.bom":
            res["source_bom_id"] = self.env.context.get("active_id")
        return res

    @api.depends("source_bom_id")
    def _compute_operation_ids(self):
        for wizard in self:
            wizard.operation_ids = wizard.source_bom_id.operation_ids

    def action_copy(self):
        self.ensure_one()
        operations = self.operation_ids.filtered(lambda o: o.bom_id == self.source_bom_id)
        targets = self.target_bom_ids - self.source_bom_id
        if not operations or not targets:
            raise UserError(self.env._("Select at least one operation and one other BoM."))

        for bom in targets:
            existing = {op.name: op for op in bom.operation_ids}
            created = {}
            for op in operations:
                if op.name in existing:
                    continue
                created[op] = op.copy({
                    "bom_id": bom.id,
                    "bom_product_template_attribute_value_ids": [Command.clear()],
                    "blocked_by_operation_ids": [Command.clear()],
                })
            # Rebuild "Blocked By" links using the operations of the target BoM
            for old, new in created.items():
                blockers = [
                    created.get(b) or existing.get(b.name)
                    for b in old.blocked_by_operation_ids
                ]
                ids = [b.id for b in blockers if b]
                if ids:
                    bom.allow_operation_dependencies = True
                    new.blocked_by_operation_ids = [Command.set(ids)]
        return {"type": "ir.actions.act_window_close"}
