# -*- coding: utf-8 -*-

from odoo import fields, models


class PosCategorySyncWizard(models.TransientModel):
    _name = "pos.category.sync.wizard"
    _description = "POS Category Sync Wizard"

    operation = fields.Selection(
        [
            ("create_internal_on_pos", "Create all Internal Category on POS Category"),
            ("link_product_with_pos", "Link all Product with POS"),
        ],
        string="Select Operation",
        required=True,
        default="create_internal_on_pos",
    )
    category_ids = fields.Many2many(
        "product.category",
        string="Name",
    )

    def action_sync_category(self):
        self.ensure_one()
        categ_model = self.env["product.category"]
        categories = self.category_ids or categ_model.search([])
        pos_categ_model = self.env["pos.category"]

        # Build/resolve POS categories by traversing parent chain.
        pos_by_internal_id = {}

        def ensure_pos_category(internal_categ):
            if internal_categ.id in pos_by_internal_id:
                return pos_by_internal_id[internal_categ.id]
            parent_pos = False
            if internal_categ.parent_id:
                parent_pos = ensure_pos_category(internal_categ.parent_id)
            pos_categ = pos_categ_model.search(
                [
                    ("name", "=", internal_categ.name),
                    ("parent_id", "=", parent_pos.id if parent_pos else False),
                ],
                limit=1,
            )
            if not pos_categ:
                pos_categ = pos_categ_model.create(
                    {
                        "name": internal_categ.name,
                        "parent_id": parent_pos.id if parent_pos else False,
                    }
                )
            pos_by_internal_id[internal_categ.id] = pos_categ
            return pos_categ

        for categ in categories:
            ensure_pos_category(categ)

        if self.operation == "link_product_with_pos":
            products = self.env["product.template"].search([("categ_id", "in", categories.ids)])
            for product in products:
                pos_categ = pos_by_internal_id.get(product.categ_id.id) or ensure_pos_category(product.categ_id)
                if pos_categ:
                    product.write({"pos_categ_ids": [(4, pos_categ.id)]})

        return {"type": "ir.actions.act_window_close"}
