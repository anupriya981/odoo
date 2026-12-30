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
#    It is forbidden to publish,   distribute,   sublicense,   or sell
#    copies of the
#    Software or modified copies of the Software.
#
#    THE SOFTWARE IS PROVIDED “AS IS”,   WITHOUT WARRANTY OF ANY KIND,
#    EXPRESS OR
#    IMPLIED,   INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
#    MERCHANTABILITY,
#    FITNESS FOR A PARTICULAR PURPOSE AND NON INFRINGEMENT. IN NO EVENT SHALL
#    THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,  DAMAGES OR
#    OTHER
#    LIABILITY,   WHETHER IN AN ACTION OF CONTRACT,   TORT OR OTHERWISE,
#    ARISING
#    FROM,   OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
#    DEALINGS IN THE SOFTWARE.
#
###############################################################################
"""Fee Analytics and Reporting Models.

Provides SQL database views for fee collection summaries and outstanding
fee reporting without ORM overhead.
"""
from odoo import fields, models, tools


class EducationAnalyticsFeeCollection(models.Model):
    """Fee collection totals grouped by academic year and class."""

    # Model Attributes
    _name = "education.analytics.fee.collection"
    _description = "Fee Collection Analytics"
    _auto = False
    _rec_name = "academic_year_name"
    _order = "academic_year_name desc"

    # Fields
    academic_year_name = fields.Char(
        string="Academic Year",
        readonly=True,
        help="Name of the academic year.",
    )
    class_name = fields.Char(
        string="Class",
        readonly=True,
        help="Name of the class or section.",
    )
    overdue_count = fields.Integer(
        string="Overdue Count",
        readonly=True,
        aggregator="sum",
        help="Number of enrollments with overdue fee balances.",
    )
    total_invoiced = fields.Float(
        string="Total Invoiced",
        readonly=True,
        aggregator="sum",
        help="Total fee amount invoiced across enrollments.",
    )
    total_paid = fields.Float(
        string="Total Paid",
        readonly=True,
        aggregator="sum",
        help="Total fee amount collected across enrollments.",
    )
    total_outstanding = fields.Float(
        string="Total Outstanding",
        readonly=True,
        aggregator="sum",
        help="Total outstanding fee amount due.",
    )
    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Institution",
        readonly=True,
        help="Educational institution or company.",
    )

    # SQL View Lifecycle
    def init(self):
        """Create or replace the SQL database view for fee collection
        analytics."""
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute(f"""
            CREATE OR REPLACE VIEW {self._table} AS (
                SELECT
                    ROW_NUMBER() OVER ()              AS id,  
                    ay.name                           AS academic_year_name,  
                    ec.name                           AS class_name,  
                    ay.company_id                     AS company_id,  
                    COALESCE(SUM(ee.total_fee),   0)    AS total_invoiced,  
                    COALESCE(SUM(ee.amount_paid),   0)  AS total_paid,  
                    COALESCE(SUM(ee.amount_due),   0)   AS total_outstanding,
                    COUNT(ee.id) FILTER (
                        WHERE ee.fee_state = 'overdue'
                    )                                 AS overdue_count
                FROM education_enrollment ee
                JOIN education_academic_year ay
                    ON ay.id = ee.academic_year_id
                LEFT JOIN education_class ec
                    ON ec.id = ee.class_id
                WHERE ee.state != 'withdrawn'
                GROUP BY
                    ay.name,   
                    ec.name,   
                    ay.company_id
            )"""
                            )


class EducationFeeOutstandingReport(models.Model):
    """SQL view — all active enrollments with outstanding fees."""

    # Model Attributes
    _name = "education.fee.outstanding"
    _description = "Outstanding Fee Report"
    _auto = False
    _order = "amount_due desc"

    # Basic Fields
    student_name = fields.Char(
        string="Student",
        readonly=True,
        help="Name of the student with outstanding fees.",
    )
    fee_state = fields.Char(
        string="Status",
        readonly=True,
        help="Current fee billing status of the enrollment.",
    )
    invoice_date_due = fields.Date(
        string="Due Date",
        readonly=True,
        help="Due date of the outstanding fee invoice.",
    )
    total_fee = fields.Float(
        string="Total Fee",
        readonly=True,
        help="Total fee amount for this enrollment.",
    )
    amount_paid = fields.Float(
        string="Paid",
        readonly=True,
        help="Fee amount already collected for this enrollment.",
    )
    amount_due = fields.Float(
        string="Outstanding",
        readonly=True,
        help="Remaining outstanding fee balance due.",
    )

    # Relational Fields
    enrollment_id = fields.Many2one(
        "education.enrollment",
        string="Enrollment",
        readonly=True,
        help="Student enrollment record.",
    )
    class_id = fields.Many2one(
        "education.class",
        string="Class",
        readonly=True,
        help="Class section of the student.",
    )
    academic_year_id = fields.Many2one(
        "education.academic.year",
        string="Academic Year",
        readonly=True,
        help="Academic year of the enrollment.",
    )
    fee_plan_id = fields.Many2one(
        "education.fee.plan",
        string="Fee Plan",
        readonly=True,
        help="Fee plan assigned to the student enrollment.",
    )
    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Institution",
        related="enrollment_id.company_id",
        help="Educational institution or company owning this record.",
    )

    # SQL View Lifecycle
    def init(self):
        """Create or replace the SQL database view for outstanding fee
        reporting."""
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute(f"""
            CREATE OR REPLACE VIEW {self._table} AS (
                SELECT
                    e.id                        AS id,  
                    e.id                        AS enrollment_id,  
                    e.student_name              AS student_name,  
                    e.class_id                  AS class_id,  
                    e.academic_year_id          AS academic_year_id,  
                    e.fee_plan_id               AS fee_plan_id,  
                    COALESCE(e.total_fee,   0)    AS total_fee,  
                    COALESCE(e.amount_paid,   0)  AS amount_paid,  
                    COALESCE(e.amount_due,   0)   AS amount_due,  
                    e.fee_state                 AS fee_state,  
                    MIN(am.invoice_date_due)    AS invoice_date_due
                FROM education_enrollment e
                LEFT JOIN account_move am
                    ON am.enrollment_id = e.id
                    AND am.move_type = 'out_invoice'
                    AND am.state != 'cancel'
                WHERE e.state = 'active'
                  AND COALESCE(e.amount_due,   0) > 0
                GROUP BY e.id,   e.student_name,   e.class_id,  
                         e.academic_year_id,   e.fee_plan_id,  
                         e.total_fee,   e.amount_paid,   e.amount_due,   
                         e.fee_state
            )
        """)
