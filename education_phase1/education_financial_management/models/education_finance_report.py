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
"""Finance reporting models (read-only SQL views for pivot / graph / list).

* ``education.finance.report.invoice``   — one row per posted fee invoice:
  billed / collected / pending / overdue amounts, fee category, ageing.
* ``education.finance.report.component`` — one row per invoice line: fee
  income by fee component (tuition, lab, transport …).
* ``education.finance.report.payment``   — one row per customer payment
  received from a student.
* ``education.finance.report.instalment`` — one row per scheduled fee
  instalment: expected, collected and pending amounts by due date.

"Fee invoices" are posted customer invoices linked to an enrollment, plus
hostel, transport and exam fee invoices.
"""

from odoo import fields, models

FEE_CATEGORIES = [
    ("tuition", "Tuition & General"),
    ("hostel", "Hostel"),
    ("transport", "Transport"),
    ("exam", "Examination"),
]
AGEING_BUCKETS = [
    ("0_paid", "Paid"),
    ("1_current", "Not yet due"),
    ("2_1_30", "1–30 days overdue"),
    ("3_31_60", "31–60 days overdue"),
    ("4_61_90", "61–90 days overdue"),
    ("5_90_plus", "90+ days overdue"),
]
PAYMENT_STATES = [
    ("not_paid", "Not Paid"),
    ("in_payment", "In Payment"),
    ("paid", "Paid"),
    ("partial", "Partially Paid"),
    ("reversed", "Reversed"),
    ("blocked", "Blocked"),
    ("invoicing_legacy", "Invoicing App Legacy"),
]

# Posted customer invoices that count as student fee invoices.
FEE_INVOICE_WHERE = """
    am.move_type = 'out_invoice'
    AND am.state = 'posted'
    AND (am.enrollment_id IS NOT NULL
         OR am.invoice_type IN ('hostel_fee', 'transportation_fee',
                                'exam_fee'))
"""

FEE_CATEGORY_SQL = """
    CASE
        WHEN am.invoice_type = 'hostel_fee' THEN 'hostel'
        WHEN am.invoice_type = 'transportation_fee' THEN 'transport'
        WHEN am.invoice_type = 'exam_fee' THEN 'exam'
        ELSE 'tuition'
    END
"""


class EducationFinanceReportInvoice(models.Model):
    """Fee invoice analysis — billed, collected, pending and ageing."""

    _name = "education.finance.report.invoice"
    _description = "Fee Invoice Analysis"
    _auto = False
    _order = "invoice_date desc, id desc"

    move_id = fields.Many2one("account.move", string="Invoice",
                              readonly=True)
    enrollment_id = fields.Many2one("education.enrollment", string="Student",
                                    readonly=True)
    partner_id = fields.Many2one("res.partner", string="Customer",
                                 readonly=True)
    class_id = fields.Many2one("education.class", string="Class",
                               readonly=True)
    academic_year_id = fields.Many2one(
        "education.academic.year", string="Academic Year", readonly=True)
    company_id = fields.Many2one("res.company", string="Institution",
                                 readonly=True)
    fee_category = fields.Selection(FEE_CATEGORIES, string="Fee Category",
                                    readonly=True)
    ageing = fields.Selection(AGEING_BUCKETS, string="Ageing", readonly=True)
    payment_state = fields.Selection(PAYMENT_STATES, string="Payment Status",
                                     readonly=True)
    invoice_date = fields.Date(string="Invoice Date", readonly=True)
    invoice_date_due = fields.Date(string="Due Date", readonly=True)
    days_overdue = fields.Integer(string="Days Overdue", readonly=True,
                                  aggregator="max")
    amount_billed = fields.Float(string="Billed", readonly=True,
                                 aggregator="sum")
    amount_collected = fields.Float(string="Collected", readonly=True,
                                    aggregator="sum")
    amount_pending = fields.Float(string="Pending", readonly=True,
                                  aggregator="sum")
    amount_overdue = fields.Float(string="Overdue", readonly=True,
                                  aggregator="sum")
    collection_rate = fields.Float(
        string="Collection Rate (%)", readonly=True, aggregator="avg",
        help="Average share of the billed amount already collected.")

    def init(self):
        """Create the SQL view behind the fee invoice analysis."""
        self.env.cr.execute(f"""
            CREATE OR REPLACE VIEW education_finance_report_invoice AS (
                SELECT
                    am.id                           AS id,
                    am.id                           AS move_id,
                    am.enrollment_id                AS enrollment_id,
                    am.partner_id                   AS partner_id,
                    am.class_id                     AS class_id,
                    am.academic_year_id             AS academic_year_id,
                    am.company_id                   AS company_id,
                    {FEE_CATEGORY_SQL}              AS fee_category,
                    CASE
                        WHEN am.amount_residual_signed <= 0 THEN '0_paid'
                        WHEN am.invoice_date_due IS NULL
                             OR am.invoice_date_due >= CURRENT_DATE
                            THEN '1_current'
                        WHEN CURRENT_DATE - am.invoice_date_due <= 30
                            THEN '2_1_30'
                        WHEN CURRENT_DATE - am.invoice_date_due <= 60
                            THEN '3_31_60'
                        WHEN CURRENT_DATE - am.invoice_date_due <= 90
                            THEN '4_61_90'
                        ELSE '5_90_plus'
                    END                             AS ageing,
                    am.payment_state                AS payment_state,
                    am.invoice_date                 AS invoice_date,
                    am.invoice_date_due             AS invoice_date_due,
                    CASE
                        WHEN am.amount_residual_signed > 0
                             AND am.invoice_date_due < CURRENT_DATE
                        THEN CURRENT_DATE - am.invoice_date_due
                    END                             AS days_overdue,
                    am.amount_total_signed          AS amount_billed,
                    am.amount_total_signed
                        - am.amount_residual_signed AS amount_collected,
                    am.amount_residual_signed       AS amount_pending,
                    CASE
                        WHEN am.amount_residual_signed > 0
                             AND am.invoice_date_due < CURRENT_DATE
                        THEN am.amount_residual_signed
                        ELSE 0
                    END                             AS amount_overdue,
                    CASE WHEN am.amount_total_signed > 0
                         THEN ROUND(((am.amount_total_signed
                                      - am.amount_residual_signed) * 100.0
                                     / am.amount_total_signed)::numeric, 2)
                    END                             AS collection_rate
                FROM account_move am
                WHERE {FEE_INVOICE_WHERE}
            )
        """)


class EducationFinanceReportComponent(models.Model):
    """Fee component analysis — income per fee component (invoice line)."""

    _name = "education.finance.report.component"
    _description = "Fee Component Analysis"
    _auto = False
    _order = "invoice_date desc, id desc"

    move_id = fields.Many2one("account.move", string="Invoice",
                              readonly=True)
    product_id = fields.Many2one("product.product", string="Product",
                                 readonly=True)
    fee_component_id = fields.Many2one(
        "education.fee.component.type", string="Fee Component",
        readonly=True)
    application_type = fields.Selection(
        [("common", "Common"), ("transport", "Transport"),
         ("hostel", "Hostel"), ("exam", "Examination")],
        string="Component Type", readonly=True)
    enrollment_id = fields.Many2one("education.enrollment", string="Student",
                                    readonly=True)
    class_id = fields.Many2one("education.class", string="Class",
                               readonly=True)
    academic_year_id = fields.Many2one(
        "education.academic.year", string="Academic Year", readonly=True)
    company_id = fields.Many2one("res.company", string="Institution",
                                 readonly=True)
    fee_category = fields.Selection(FEE_CATEGORIES, string="Fee Category",
                                    readonly=True)
    invoice_date = fields.Date(string="Invoice Date", readonly=True)
    amount_billed = fields.Float(string="Billed", readonly=True,
                                 aggregator="sum")
    amount_collected = fields.Float(
        string="Collected", readonly=True, aggregator="sum",
        help="Collected amount of the invoice, shared across its lines "
             "in proportion to each line.")
    amount_pending = fields.Float(string="Pending", readonly=True,
                                  aggregator="sum")

    def init(self):
        """Create the SQL view behind the fee component analysis."""
        self.env.cr.execute(f"""
            CREATE OR REPLACE VIEW education_finance_report_component AS (
                SELECT
                    aml.id                          AS id,
                    am.id                           AS move_id,
                    aml.product_id                  AS product_id,
                    ct.id                           AS fee_component_id,
                    ct.application_type             AS application_type,
                    am.enrollment_id                AS enrollment_id,
                    am.class_id                     AS class_id,
                    am.academic_year_id             AS academic_year_id,
                    am.company_id                   AS company_id,
                    {FEE_CATEGORY_SQL}              AS fee_category,
                    am.invoice_date                 AS invoice_date,
                    aml.price_subtotal              AS amount_billed,
                    CASE WHEN am.amount_total_signed <> 0
                         THEN aml.price_subtotal
                              * (am.amount_total_signed
                                 - am.amount_residual_signed)
                              / am.amount_total_signed
                         ELSE 0
                    END                             AS amount_collected,
                    aml.price_subtotal
                        - CASE WHEN am.amount_total_signed <> 0
                               THEN aml.price_subtotal
                                    * (am.amount_total_signed
                                       - am.amount_residual_signed)
                                    / am.amount_total_signed
                               ELSE 0
                          END                       AS amount_pending
                FROM account_move_line aml
                JOIN account_move am ON am.id = aml.move_id
                LEFT JOIN LATERAL (
                    SELECT t.id, t.application_type
                    FROM education_fee_component_type t
                    WHERE t.product_id = aml.product_id
                    ORDER BY t.id
                    LIMIT 1
                ) ct ON TRUE
                WHERE {FEE_INVOICE_WHERE}
                  AND aml.display_type = 'product'
            )
        """)


class EducationFinanceReportPayment(models.Model):
    """Fee payments received from students."""

    _name = "education.finance.report.payment"
    _description = "Fee Payments Received"
    _auto = False
    _order = "date desc, id desc"

    payment_id = fields.Many2one("account.payment", string="Payment",
                                 readonly=True)
    partner_id = fields.Many2one("res.partner", string="Student Account",
                                 readonly=True)
    enrollment_id = fields.Many2one(
        "education.enrollment", string="Student", readonly=True,
        help="Latest enrollment of the paying student.")
    class_id = fields.Many2one("education.class", string="Class",
                               readonly=True)
    academic_year_id = fields.Many2one(
        "education.academic.year", string="Academic Year", readonly=True)
    journal_id = fields.Many2one("account.journal", string="Journal",
                                 readonly=True)
    company_id = fields.Many2one("res.company", string="Institution",
                                 readonly=True)
    date = fields.Date(string="Payment Date", readonly=True)
    amount = fields.Float(string="Amount Received", readonly=True,
                          aggregator="sum")

    def init(self):
        """Create the SQL view behind the fee payments report."""
        self.env.cr.execute("""
            CREATE OR REPLACE VIEW education_finance_report_payment AS (
                SELECT
                    p.id                            AS id,
                    p.id                            AS payment_id,
                    p.partner_id                    AS partner_id,
                    en.id                           AS enrollment_id,
                    en.class_id                     AS class_id,
                    en.academic_year_id             AS academic_year_id,
                    p.journal_id                    AS journal_id,
                    p.company_id                    AS company_id,
                    p.date                          AS date,
                    p.amount                        AS amount
                FROM account_payment p
                JOIN LATERAL (
                    SELECT e.id, e.class_id, e.academic_year_id
                    FROM education_enrollment e
                    WHERE e.student_partner_id = p.partner_id
                    ORDER BY e.id DESC
                    LIMIT 1
                ) en ON TRUE
                WHERE p.payment_type = 'inbound'
                  AND p.partner_type = 'customer'
                  AND p.state NOT IN ('draft', 'canceled', 'rejected')
            )
        """)


class EducationFinanceReportInstalment(models.Model):
    """Instalment schedule — expected vs collected by due date."""

    _name = "education.finance.report.instalment"
    _description = "Fee Instalment Schedule"
    _auto = False
    _order = "due_date, id"

    instalment_id = fields.Many2one(
        "education.enrollment.installment", string="Instalment",
        readonly=True)
    name = fields.Char(string="Instalment", readonly=True)
    enrollment_id = fields.Many2one("education.enrollment", string="Student",
                                    readonly=True)
    class_id = fields.Many2one("education.class", string="Class",
                               readonly=True)
    academic_year_id = fields.Many2one(
        "education.academic.year", string="Academic Year", readonly=True)
    company_id = fields.Many2one("res.company", string="Institution",
                                 readonly=True)
    invoice_id = fields.Many2one("account.move", string="Invoice",
                                 readonly=True)
    due_date = fields.Date(string="Due Date", readonly=True)
    fee_state = fields.Selection(
        [("draft", "Pending"), ("invoiced", "Invoiced"),
         ("partial", "Partially Paid"), ("paid", "Paid"),
         ("overdue", "Overdue")],
        string="Status", readonly=True)
    invoiced = fields.Selection(
        [("yes", "Invoiced"), ("no", "Not invoiced yet")],
        string="Invoice", readonly=True)
    amount_expected = fields.Float(string="Expected", readonly=True,
                                   aggregator="sum")
    amount_collected = fields.Float(string="Collected", readonly=True,
                                    aggregator="sum")
    amount_pending = fields.Float(string="Pending", readonly=True,
                                  aggregator="sum")

    def init(self):
        """Create the SQL view behind the instalment schedule."""
        self.env.cr.execute("""
            CREATE OR REPLACE VIEW education_finance_report_instalment AS (
                SELECT
                    i.id                            AS id,
                    i.id                            AS instalment_id,
                    i.name                          AS name,
                    i.enrollment_id                 AS enrollment_id,
                    e.class_id                      AS class_id,
                    e.academic_year_id              AS academic_year_id,
                    ay.company_id                   AS company_id,
                    inv.id                          AS invoice_id,
                    i.due_date                      AS due_date,
                    i.fee_state                     AS fee_state,
                    CASE WHEN inv.id IS NULL THEN 'no' ELSE 'yes' END
                                                    AS invoiced,
                    COALESCE(i.amount, 0)           AS amount_expected,
                    CASE WHEN inv.id IS NOT NULL
                         THEN inv.amount_total_signed
                              - inv.amount_residual_signed
                         ELSE 0
                    END                             AS amount_collected,
                    GREATEST(
                        COALESCE(i.amount, 0)
                        - CASE WHEN inv.id IS NOT NULL
                               THEN inv.amount_total_signed
                                    - inv.amount_residual_signed
                               ELSE 0
                          END, 0)                   AS amount_pending
                FROM education_enrollment_installment i
                JOIN education_enrollment e ON e.id = i.enrollment_id
                LEFT JOIN education_academic_year ay
                    ON ay.id = e.academic_year_id
                LEFT JOIN account_move inv
                    ON inv.id = i.invoice_id AND inv.state <> 'cancel'
                WHERE e.state <> 'withdrawn'
            )
        """)
