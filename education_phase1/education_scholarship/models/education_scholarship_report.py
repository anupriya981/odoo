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
"""Scholarship reporting models (read-only SQL views for analysis).

* ``education.scholarship.report.application`` — one row per application:
  status, scholarship, type, student, class, income, applied / approved
  amount and approval rate.
* ``education.scholarship.report.utilisation`` — one row per scholarship
  programme: seats, applications by status, approved count, seats left and
  utilisation.
* ``education.scholarship.report.disbursement`` — one row per scholarship
  bill: amount billed, disbursed (paid) and pending.
"""

from odoo import fields, models

SCHOLARSHIP_TYPES = [
    ("merit", "Merit-based"),
    ("need", "Need-based"),
    ("sports", "Sports/Athletics"),
    ("other", "Other"),
]
SCHOLARSHIP_STATES = [
    ("draft", "Draft"),
    ("active", "Active"),
    ("closed", "Closed"),
]
APPLICATION_STATES = [
    ("draft", "Draft"),
    ("submitted", "Submitted"),
    ("review", "Under Review"),
    ("approved", "Approved"),
    ("rejected", "Rejected"),
]


class EducationScholarshipReportApplication(models.Model):
    """Application analysis — one row per scholarship application."""

    _name = "education.scholarship.report.application"
    _description = "Scholarship Application Analysis"
    _auto = False
    _order = "application_date desc, id desc"

    scholarship_id = fields.Many2one(
        "education.scholarship",
        string="Scholarship",
        readonly=True,
        help="Scholarship program applied for.",
    )
    scholarship_type = fields.Selection(
        SCHOLARSHIP_TYPES,
        string="Scholarship Type",
        readonly=True,
        help="Classification of the scholarship program.",
    )
    academic_year_id = fields.Many2one(
        "education.academic.year",
        string="Academic Year",
        readonly=True,
        help="Academic year of the scholarship application.",
    )
    student_id = fields.Many2one(
        "education.enrollment",
        string="Student",
        readonly=True,
        help="Enrolled student who submitted the application.",
    )
    class_id = fields.Many2one(
        "education.class",
        string="Class",
        readonly=True,
        help="Academic class section of the applicant.",
    )
    company_id = fields.Many2one(
        "res.company",
        string="Institution",
        readonly=True,
        help="Educational institution or company.",
    )
    state = fields.Selection(
        APPLICATION_STATES,
        string="Application Status",
        readonly=True,
        help="Processing state of the scholarship application.",
    )
    application_date = fields.Date(
        string="Application Date",
        readonly=True,
        help="Submission date of the application.",
    )
    family_income = fields.Float(
        string="Avg Family Income",
        readonly=True,
        aggregator="avg",
        help="Average annual family income of the applicants.",
    )
    applied_amount = fields.Float(
        string="Amount Applied For",
        readonly=True,
        aggregator="sum",
        help="Total scholarship grant amount applied for.",
    )
    approved_amount = fields.Float(
        string="Amount Approved",
        readonly=True,
        aggregator="sum",
        help="Total scholarship amount approved.",
    )
    approval_rate = fields.Float(
        string="Approval Rate (%)", readonly=True, aggregator="avg",
        help="Approved share of decided applications (approved or "
             "rejected). Correct for any grouping because each decided row "
             "is 100 (approved) or 0 (rejected).")

    def init(self):
        """Create the SQL view behind the application analysis."""
        self.env.cr.execute("""
            CREATE OR REPLACE VIEW
                education_scholarship_report_application AS (
                SELECT
                    app.id                          AS id,
                    app.scholarship_id              AS scholarship_id,
                    sch.scholarship_type            AS scholarship_type,
                    sch.academic_year_id            AS academic_year_id,
                    app.student_id                  AS student_id,
                    en.class_id                     AS class_id,
                    ay.company_id                   AS company_id,
                    app.state                       AS state,
                    app.application_date            AS application_date,
                    app.family_income               AS family_income,
                    COALESCE(sch.amount, 0)         AS applied_amount,
                    CASE WHEN app.state = 'approved'
                         THEN COALESCE(sch.amount, 0) ELSE 0
                    END                             AS approved_amount,
                    CASE app.state
                        WHEN 'approved' THEN 100.0
                        WHEN 'rejected' THEN 0.0
                    END                             AS approval_rate
                FROM education_scholarship_application app
                JOIN education_scholarship sch
                    ON sch.id = app.scholarship_id
                LEFT JOIN education_academic_year ay
                    ON ay.id = sch.academic_year_id
                LEFT JOIN education_enrollment en
                    ON en.id = app.student_id
            )
        """)


class EducationScholarshipReportUtilisation(models.Model):
    """Programme utilisation — one row per scholarship programme."""

    _name = "education.scholarship.report.utilisation"
    _description = "Scholarship Utilisation"
    _auto = False
    _order = "academic_year_id desc, scholarship_id"

    scholarship_id = fields.Many2one(
        "education.scholarship",
        string="Scholarship",
        readonly=True,
        help="Scholarship program being tracked.",
    )
    scholarship_type = fields.Selection(
        SCHOLARSHIP_TYPES,
        string="Scholarship Type",
        readonly=True,
        help="Category or type of the scholarship program.",
    )
    state = fields.Selection(
        SCHOLARSHIP_STATES,
        string="Programme Status",
        readonly=True,
        help="Current operational status of the scholarship.",
    )
    academic_year_id = fields.Many2one(
        "education.academic.year",
        string="Academic Year",
        readonly=True,
        help="Academic year of the scholarship program.",
    )
    company_id = fields.Many2one(
        "res.company",
        string="Institution",
        readonly=True,
        help="Educational institution or company.",
    )
    start_date = fields.Date(
        string="Applications Open",
        readonly=True,
        help="Opening date for accepting applications.",
    )
    end_date = fields.Date(
        string="Applications Close",
        readonly=True,
        help="Deadline date for submitting applications.",
    )
    amount = fields.Float(
        string="Award Amount",
        readonly=True,
        aggregator="avg",
        help="Fixed award amount per scholarship recipient.",
    )
    seats = fields.Integer(
        string="Available Awards",
        readonly=True,
        aggregator="sum",
        help="Total number of scholarship awards available.",
    )
    applications = fields.Integer(
        string="Applications",
        readonly=True,
        aggregator="sum",
        help="Total number of applications received.",
    )
    draft_count = fields.Integer(
        string="Draft",
        readonly=True,
        aggregator="sum",
        help="Number of applications currently in draft state.",
    )
    pending_count = fields.Integer(
        string="Awaiting Decision", readonly=True, aggregator="sum",
        help="Submitted or under review.")
    approved_count = fields.Integer(
        string="Approved",
        readonly=True,
        aggregator="sum",
        help="Number of approved scholarship applications.",
    )
    rejected_count = fields.Integer(
        string="Rejected",
        readonly=True,
        aggregator="sum",
        help="Number of rejected scholarship applications.",
    )
    approved_amount = fields.Float(
        string="Total Approved Amount",
        readonly=True,
        aggregator="sum",
        help="Total monetary amount allocated to approved awards.",
    )
    seats_left = fields.Integer(
        string="Awards Left", readonly=True, aggregator="sum",
        help="Only for programmes with a limited number of awards.")
    utilisation = fields.Float(
        string="Utilisation (%)", readonly=True, aggregator="avg",
        help="Approved applications as a share of the available awards.")

    def init(self):
        """Create the SQL view behind the utilisation report."""
        self.env.cr.execute("""
            CREATE OR REPLACE VIEW
                education_scholarship_report_utilisation AS (
                SELECT
                    sch.id                          AS id,
                    sch.id                          AS scholarship_id,
                    sch.scholarship_type            AS scholarship_type,
                    sch.state                       AS state,
                    sch.academic_year_id            AS academic_year_id,
                    ay.company_id                   AS company_id,
                    sch.start_date                  AS start_date,
                    sch.end_date                    AS end_date,
                    COALESCE(sch.amount, 0)         AS amount,
                    COALESCE(sch.available_scholarships, 0) AS seats,
                    COALESCE(a.total, 0)            AS applications,
                    COALESCE(a.draft_count, 0)      AS draft_count,
                    COALESCE(a.pending_count, 0)    AS pending_count,
                    COALESCE(a.approved_count, 0)   AS approved_count,
                    COALESCE(a.rejected_count, 0)   AS rejected_count,
                    COALESCE(a.approved_count, 0)
                        * COALESCE(sch.amount, 0)   AS approved_amount,
                    CASE WHEN COALESCE(sch.available_scholarships, 0) > 0
                         THEN GREATEST(sch.available_scholarships
                                       - COALESCE(a.approved_count, 0), 0)
                    END                             AS seats_left,
                    CASE WHEN COALESCE(sch.available_scholarships, 0) > 0
                         THEN ROUND(COALESCE(a.approved_count, 0) * 100.0
                                    / sch.available_scholarships, 2)
                    END                             AS utilisation
                FROM education_scholarship sch
                LEFT JOIN education_academic_year ay
                    ON ay.id = sch.academic_year_id
                LEFT JOIN (
                    SELECT
                        scholarship_id,
                        COUNT(*)                                   AS total,
                        COUNT(*) FILTER (WHERE state = 'draft')
                            AS draft_count,
                        COUNT(*) FILTER (
                            WHERE state IN ('submitted', 'review')
                        )   AS pending_count,
                        COUNT(*) FILTER (WHERE state = 'approved')
                            AS approved_count,
                        COUNT(*) FILTER (WHERE state = 'rejected')
                            AS rejected_count
                    FROM education_scholarship_application
                    GROUP BY scholarship_id
                ) a ON a.scholarship_id = sch.id
            )
        """)


class EducationScholarshipReportDisbursement(models.Model):
    """Disbursement — one row per scholarship bill."""

    _name = "education.scholarship.report.disbursement"
    _description = "Scholarship Disbursement"
    _auto = False
    _order = "invoice_date desc, id desc"

    scholarship_id = fields.Many2one(
        "education.scholarship",
        string="Scholarship",
        readonly=True,
        help="Scholarship program associated with this bill.",
    )
    scholarship_type = fields.Selection(
        SCHOLARSHIP_TYPES,
        string="Scholarship Type",
        readonly=True,
        help="Classification of the scholarship program.",
    )
    student_id = fields.Many2one(
        "education.enrollment",
        string="Student",
        readonly=True,
        help="Student receiving the scholarship disbursement.",
    )
    partner_id = fields.Many2one(
        "res.partner",
        string="Beneficiary",
        readonly=True,
        help="Beneficiary partner receiving the payout.",
    )
    company_id = fields.Many2one(
        "res.company",
        string="Institution",
        readonly=True,
        help="Educational institution or company.",
    )
    invoice_date = fields.Date(
        string="Bill Date",
        readonly=True,
        help="Issue date of the disbursement bill.",
    )
    state = fields.Selection(
        [("draft", "Draft"), ("posted", "Posted")],
        string="Bill Status",
        readonly=True,
        help="Accounting state of the disbursement bill.",
    )
    payment_state = fields.Selection(
        [("not_paid", "Not Paid"), ("in_payment", "In Payment"),
         ("paid", "Paid"), ("partial", "Partially Paid"),
         ("reversed", "Reversed"), ("blocked", "Blocked"),
         ("invoicing_legacy", "Invoicing App Legacy")],
        string="Payment Status",
        readonly=True,
        help="Payment reconciliation status of the bill.",
    )
    amount_billed = fields.Float(
        string="Awarded (Billed)",
        readonly=True,
        aggregator="sum",
        help="Total awarded scholarship amount billed.",
    )
    amount_disbursed = fields.Float(
        string="Disbursed (Paid)",
        readonly=True,
        aggregator="sum",
        help="Disbursed or paid scholarship amount.",
    )
    amount_pending = fields.Float(
        string="Pending Disbursal",
        readonly=True,
        aggregator="sum",
        help="Pending balance remaining to be disbursed.",
    )

    def init(self):
        """Create the SQL view behind the disbursement report."""
        self.env.cr.execute("""
            CREATE OR REPLACE VIEW
                education_scholarship_report_disbursement AS (
                SELECT
                    am.id                           AS id,
                    app.scholarship_id              AS scholarship_id,
                    sch.scholarship_type            AS scholarship_type,
                    app.student_id                  AS student_id,
                    am.partner_id                   AS partner_id,
                    am.company_id                   AS company_id,
                    am.invoice_date                 AS invoice_date,
                    am.state                        AS state,
                    am.payment_state                AS payment_state,
                    ABS(am.amount_total_signed)     AS amount_billed,
                    ABS(am.amount_total_signed)
                        - ABS(am.amount_residual_signed) AS amount_disbursed,
                    ABS(am.amount_residual_signed)  AS amount_pending
                FROM education_scholarship_application app
                JOIN account_move am ON am.id = app.invoice_id
                JOIN education_scholarship sch ON sch.id = app.scholarship_id
                WHERE am.move_type = 'in_invoice'
                  AND am.state IN ('draft', 'posted')
            )
        """)
