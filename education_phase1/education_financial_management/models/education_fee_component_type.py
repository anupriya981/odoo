# -*- coding: utf-8 -*-
###############################################################################
#
#    Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2026-TODAY Cybrosys Technologies(
#    <https://www.cybrosys.com>).
#    Author: Cybrosys Techno Solutions(<https://www.cybrosys.com>)
#
#    This program is under the terms of the Odoo Proprietary License v1.0 (
#    OPL-1)
#    It is forbidden to publish, distribute, sublicense, or sell copies of the
#    Software or modified copies of the Software.
#
#    THE SOFTWARE IS PROVIDED “AS IS”, WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
#    IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
#    FITNESS FOR A PARTICULAR PURPOSE AND NON INFRINGEMENT. IN NO EVENT SHALL
#    THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,DAMAGES OR OTHER
#    LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE,ARISING
#    FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
#    DEALINGS IN THE SOFTWARE.
#
###############################################################################
"""Fee Component Type Definition for Education ERP.

Defines categories of school fees (Tuition, Transport, Hostel, Exam, etc.)
and maps each component to an underlying accounting product.
"""
from odoo import fields, models


class EducationFeeComponentType(models.Model):
    """Education Fee Component Type linking fees to accounting products."""

    # Model Attributes
    _name = "education.fee.component.type"
    _description = "Education Fee Component Type"
    _order = "name"

    # Basic Fields
    name = fields.Char(
        string="Name",
        required=True,
        help="Name of the fee component (e.g. Tuition Fee, Library Fee).",
    )
    application_type = fields.Selection(
        selection=[
            ("common", "Common"),
            ("transport", "Transport"),
            ("hostel", "Hostel"),
            ("exam", "Examination"),
        ],
        string="Application Type",
        required=True,
        default="common",
        help="Scope or category of fee (Common, Transport, Hostel, Exam).",
    )

    # Relational Fields
    product_id = fields.Many2one(
        comodel_name="product.product",
        string="Product",
        required=True,
        help="Underlying invoicing product linked to this fee component.",
    )
