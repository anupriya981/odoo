# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class CwlPricelistRule(models.Model):
    _name = "cwl.pricelist.rule"
    _description = "CWL Pricelist Rule"
    _order = "id desc"

    name = fields.Char(string="Rule Name", compute="_compute_name", store=True)
    active = fields.Boolean(default=True)
    pricelist_id = fields.Many2one("product.pricelist", string="Pricelist")
    apply_on = fields.Selection(
        [
            ("all_products", "All Products"),
            ("product_category", "Product Category"),
            ("product", "Product"),
            ("product_variant", "Product Variant"),
        ],
        string="Apply On",
        default="all_products",
        required=True,
    )
    product_category_id = fields.Many2one("product.category", string="Product Category")
    product_tmpl_id = fields.Many2one("product.template", string="Product")
    product_id = fields.Many2one(
        "product.product",
        string="Product Variant",
        domain="[('product_tmpl_id', '=', product_tmpl_id)]",
    )
    currency_id = fields.Many2one(
        "res.currency",
        string="Currency",
        required=True,
        default=lambda self: self.env.company.currency_id.id,
    )
    min_quantity = fields.Float(string="Min. Quantity", default=0.0)
    date_start = fields.Date(string="Validity From")
    date_end = fields.Date(string="Validity To")

    @api.depends("apply_on", "product_category_id", "product_tmpl_id", "product_id")
    def _compute_name(self):
        labels = dict(self._fields["apply_on"].selection)
        for rec in self:
            if rec.apply_on == "product_category" and rec.product_category_id:
                rec.name = "%s: %s" % (labels[rec.apply_on], rec.product_category_id.display_name)
            elif rec.apply_on == "product" and rec.product_tmpl_id:
                rec.name = "%s: %s" % (labels[rec.apply_on], rec.product_tmpl_id.display_name)
            elif rec.apply_on == "product_variant" and rec.product_id:
                rec.name = "%s: %s" % (labels[rec.apply_on], rec.product_id.display_name)
            else:
                rec.name = labels.get(rec.apply_on, _("Rule"))

    @api.onchange("apply_on")
    def _onchange_apply_on(self):
        for rec in self:
            if rec.apply_on != "product_category":
                rec.product_category_id = False
            if rec.apply_on != "product":
                rec.product_tmpl_id = False
            if rec.apply_on != "product_variant":
                rec.product_id = False

    @api.constrains("apply_on", "product_category_id", "product_tmpl_id", "product_id")
    def _check_apply_on_target(self):
        for rec in self:
            if rec.apply_on == "product_category" and not rec.product_category_id:
                raise ValidationError(_("Product Category is required when Apply On is Product Category."))
            if rec.apply_on == "product" and not rec.product_tmpl_id:
                raise ValidationError(_("Product is required when Apply On is Product."))
            if rec.apply_on == "product_variant" and not rec.product_id:
                raise ValidationError(_("Product Variant is required when Apply On is Product Variant."))

    @api.constrains("date_start", "date_end")
    def _check_validity_period(self):
        for rec in self:
            if rec.date_start and rec.date_end and rec.date_end < rec.date_start:
                raise ValidationError(_("Validity end date cannot be earlier than start date."))

