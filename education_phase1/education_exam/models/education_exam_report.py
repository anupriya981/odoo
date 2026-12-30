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
"""Exam reporting models (read-only SQL views for pivot / graph / list).

Three reporting views are provided:

* ``education.exam.report.result``  — one row per published / draft result
  line; the base for pass-rate, grade distribution, subject performance and
  absentee analysis.
* ``education.exam.report.student`` — one row per student per exam
  (published results only): overall marks, percentage, result and class rank.
* ``education.exam.report.fee``     — one row per posted exam-fee invoice:
  billed, collected, pending and overdue amounts per exam.
"""

from odoo import fields, models

EXAM_TYPES = [
    ("unit_test", "Unit Test"),
    ("mid_term", "Mid-Term"),
    ("final", "Final Exam"),
    ("practical", "Practical"),
    ("supplementary", "Supplementary"),
]


class EducationExamReportResult(models.Model):
    """Result analysis — one row per exam result line."""

    _name = "education.exam.report.result"
    _description = "Exam Result Analysis"
    _auto = False
    _order = "exam_id, class_id, subject_id"

    exam_id = fields.Many2one(
        "education.exam",
        string="Exam",
        readonly=True,
        help="Examination of the result line.",
    )
    exam_type = fields.Selection(EXAM_TYPES, string="Exam Type",
                                 readonly=True,
        help="Type of the examination (unit test, mid-term, final, practical "
             "or supplementary).",
    )
    academic_year_id = fields.Many2one(
        "education.academic.year", string="Academic Year", readonly=True,
        help="Academic year of the examination.",
    )
    class_id = fields.Many2one("education.class", string="Class",
                               readonly=True,
        help="Class of the student.",
    )
    subject_id = fields.Many2one("education.subject", string="Subject",
                                 readonly=True,
        help="Subject of the paper.",
    )
    enrollment_id = fields.Many2one("education.enrollment", string="Student",
                                    readonly=True,
        help="Student the result belongs to.",
    )
    company_id = fields.Many2one("res.company", string="Institution",
                                 readonly=True,
        help="Institution the result belongs to.",
    )
    state = fields.Selection(
        [("draft", "Draft"), ("published", "Published")],
        string="Result Status", readonly=True,
        help="Draft results are still being entered; published results are "
             "final.",
    )
    result = fields.Selection(
        [("pass", "Pass"), ("fail", "Fail"), ("absent", "Absent")],
        string="Result", readonly=True,
        help="Pass, Fail or Absent for this result line.",
    )
    grade = fields.Char(
        string="Grade",
        readonly=True,
        help="Grade obtained, from the exam's grading system.",
    )

    marks_obtained = fields.Float(string="Avg Marks", readonly=True,
                                  aggregator="avg",
        help="Marks scored. Averaged when results are grouped.",
    )
    max_marks = fields.Float(string="Max Marks", readonly=True,
                             aggregator="avg",
        help="Maximum marks of the paper. Averaged when results are grouped.",
    )
    percentage = fields.Float(string="Avg Percentage (%)", readonly=True,
                              aggregator="avg",
                              help="Average over students who appeared.")
    highest_percentage = fields.Float(string="Highest (%)", readonly=True,
                                      aggregator="max",
        help="Highest percentage among the students who appeared.",
    )
    lowest_percentage = fields.Float(string="Lowest (%)", readonly=True,
                                     aggregator="min",
        help="Lowest percentage among the students who appeared.",
    )
    pass_rate = fields.Float(
        string="Pass Rate (%)", readonly=True, aggregator="avg",
        help="Share of appeared students who passed. Correct for any "
             "grouping because each row is 100 (pass) or 0 (fail).")
    appeared = fields.Integer(string="Appeared", readonly=True,
                              aggregator="sum",
        help="Number of results of students who attended the paper.",
    )
    passed = fields.Integer(
        string="Passed",
        readonly=True,
        aggregator="sum",
        help="Number of results with a Pass.",
    )
    failed = fields.Integer(
        string="Failed",
        readonly=True,
        aggregator="sum",
        help="Number of results with a Fail.",
    )
    absent_count = fields.Integer(string="Absent", readonly=True,
                                  aggregator="sum",
        help="Number of results of students who were absent.",
    )

    def init(self):
        """Create the SQL view behind the result analysis."""
        self.env.cr.execute("""
            CREATE OR REPLACE VIEW education_exam_report_result AS (
                SELECT
                    er.id                       AS id,
                    er.exam_id                  AS exam_id,
                    ex.exam_type                AS exam_type,
                    ex.academic_year_id         AS academic_year_id,
                    er.class_id                 AS class_id,
                    er.subject_id               AS subject_id,
                    er.enrollment_id            AS enrollment_id,
                    er.company_id               AS company_id,
                    er.state                    AS state,
                    er.pass_fail                AS result,
                    er.grade                    AS grade,
                    er.marks_obtained           AS marks_obtained,
                    er.max_marks                AS max_marks,
                    CASE WHEN COALESCE(er.absent, FALSE)
                              OR er.pass_fail = 'absent'
                         THEN NULL ELSE er.percentage END   AS percentage,
                    CASE WHEN COALESCE(er.absent, FALSE)
                              OR er.pass_fail = 'absent'
                         THEN NULL ELSE er.percentage
                    END AS highest_percentage,
                    CASE WHEN COALESCE(er.absent, FALSE)
                              OR er.pass_fail = 'absent'
                         THEN NULL ELSE er.percentage
                    END AS lowest_percentage,
                    CASE
                        WHEN COALESCE(er.absent, FALSE)
                             OR er.pass_fail = 'absent' THEN NULL
                        WHEN er.pass_fail = 'pass' THEN 100.0
                        WHEN er.pass_fail = 'fail' THEN 0.0
                    END                                     AS pass_rate,
                    CASE WHEN COALESCE(er.absent, FALSE)
                              OR er.pass_fail = 'absent'
                         THEN 0 ELSE 1 END                  AS appeared,
                    CASE WHEN er.pass_fail = 'pass'
                              AND NOT COALESCE(er.absent, FALSE)
                         THEN 1 ELSE 0 END                  AS passed,
                    CASE WHEN er.pass_fail = 'fail'
                              AND NOT COALESCE(er.absent, FALSE)
                         THEN 1 ELSE 0 END                  AS failed,
                    CASE WHEN COALESCE(er.absent, FALSE)
                              OR er.pass_fail = 'absent'
                         THEN 1 ELSE 0 END                  AS absent_count
                FROM education_exam_result er
                JOIN education_exam ex ON ex.id = er.exam_id
            )
        """)


class EducationExamReportStudent(models.Model):
    """Student performance — one row per student per exam (published)."""

    _name = "education.exam.report.student"
    _description = "Exam Student Performance"
    _auto = False
    _order = "exam_id, class_id, class_rank, enrollment_id"

    exam_id = fields.Many2one(
        "education.exam",
        string="Exam",
        readonly=True,
        help="Examination the totals belong to.",
    )
    exam_type = fields.Selection(EXAM_TYPES, string="Exam Type",
                                 readonly=True,
        help="Type of the examination (unit test, mid-term, final, practical "
             "or supplementary).",
    )
    academic_year_id = fields.Many2one(
        "education.academic.year", string="Academic Year", readonly=True,
        help="Academic year of the examination.",
    )
    class_id = fields.Many2one("education.class", string="Class",
                               readonly=True,
        help="Class of the student.",
    )
    enrollment_id = fields.Many2one("education.enrollment", string="Student",
                                    readonly=True,
        help="Student the totals belong to.",
    )
    company_id = fields.Many2one("res.company", string="Institution",
                                 readonly=True,
        help="Institution the student belongs to.",
    )
    result = fields.Selection(
        [("pass", "Pass"), ("fail", "Fail"), ("absent", "Absent")],
        string="Overall Result", readonly=True,
        help="Overall result: Fail if any subject is failed, Absent if the "
             "student missed a paper but failed none, otherwise Pass.",
    )
    subject_count = fields.Integer(string="Subjects", readonly=True,
                                   aggregator="sum",
        help="Number of subjects with a published result.",
    )
    total_marks = fields.Float(string="Total Marks", readonly=True,
                               aggregator="sum",
        help="Sum of the marks scored over all subjects.",
    )
    total_max_marks = fields.Float(string="Total Max Marks", readonly=True,
                                   aggregator="sum",
        help="Sum of the maximum marks over all subjects.",
    )
    percentage = fields.Float(string="Overall (%)", readonly=True,
                              aggregator="avg",
        help="Total marks as a percentage of the total maximum marks.",
    )
    failed_subjects = fields.Integer(string="Failed Subjects", readonly=True,
                                     aggregator="sum",
        help="Number of subjects the student failed.",
    )
    absent_subjects = fields.Integer(string="Absent Subjects", readonly=True,
                                     aggregator="sum",
        help="Number of subjects the student was absent for.",
    )
    class_rank = fields.Integer(
        string="Class Rank", readonly=True, aggregator="min",
        help="Rank within the exam and class, among students who passed "
             "every subject.")

    def init(self):
        """Create the SQL view behind the student performance report."""
        self.env.cr.execute("""
            CREATE OR REPLACE VIEW education_exam_report_student AS (
                WITH agg AS (
                    SELECT
                        er.exam_id,
                        er.enrollment_id,
                        er.class_id,
                        er.company_id,
                        COUNT(*)                         AS subject_count,
                        SUM(er.marks_obtained)           AS total_marks,
                        SUM(er.max_marks)                AS total_max_marks,
                        COUNT(*) FILTER (
                            WHERE er.pass_fail = 'fail'
                              AND NOT COALESCE(er.absent, FALSE)
                        )                                AS failed_subjects,
                        COUNT(*) FILTER (
                            WHERE COALESCE(er.absent, FALSE)
                               OR er.pass_fail = 'absent'
                        )                                AS absent_subjects
                    FROM education_exam_result er
                    WHERE er.state = 'published'
                    GROUP BY er.exam_id, er.enrollment_id, er.class_id,
                             er.company_id
                ),
                calc AS (
                    SELECT
                        agg.*,
                        CASE WHEN agg.total_max_marks > 0
                             THEN ROUND((agg.total_marks * 100.0
                                         / agg.total_max_marks)::numeric, 2)
                             ELSE 0 END                  AS percentage,
                        CASE
                            WHEN agg.failed_subjects > 0 THEN 'fail'
                            WHEN agg.absent_subjects > 0 THEN 'absent'
                            ELSE 'pass'
                        END                              AS result
                    FROM agg
                )
                SELECT
                    ROW_NUMBER() OVER (
                        ORDER BY calc.exam_id, calc.class_id,
                                 calc.enrollment_id
                    )                                    AS id,
                    calc.exam_id                         AS exam_id,
                    ex.exam_type                         AS exam_type,
                    ex.academic_year_id                  AS academic_year_id,
                    calc.class_id                        AS class_id,
                    calc.enrollment_id                   AS enrollment_id,
                    calc.company_id                      AS company_id,
                    calc.result                          AS result,
                    calc.subject_count                   AS subject_count,
                    calc.total_marks                     AS total_marks,
                    calc.total_max_marks                 AS total_max_marks,
                    calc.percentage                      AS percentage,
                    calc.failed_subjects                 AS failed_subjects,
                    calc.absent_subjects                 AS absent_subjects,
                    CASE WHEN calc.result = 'pass' THEN
                        RANK() OVER (
                            PARTITION BY calc.exam_id, calc.class_id,
                                         calc.result
                            ORDER BY calc.percentage DESC
                        )
                    END                                  AS class_rank
                FROM calc
                JOIN education_exam ex ON ex.id = calc.exam_id
            )
        """)


class EducationExamReportFee(models.Model):
    """Exam fee collection — one row per posted exam-fee invoice."""

    _name = "education.exam.report.fee"
    _description = "Exam Fee Collection"
    _auto = False
    _order = "invoice_date desc, id desc"

    exam_id = fields.Many2one(
        "education.exam",
        string="Exam",
        readonly=True,
        help="Examination the fee was charged for.",
    )
    partner_id = fields.Many2one("res.partner", string="Student",
                                 readonly=True,
        help="Customer (student account) the invoice was issued to.",
    )
    company_id = fields.Many2one("res.company", string="Institution",
                                 readonly=True,
        help="Institution that issued the invoice.",
    )
    invoice_date = fields.Date(
        string="Invoice Date",
        readonly=True,
        help="Date of the posted invoice.",
    )
    invoice_date_due = fields.Date(
        string="Due Date",
        readonly=True,
        help="Date by which the invoice should be paid.",
    )
    payment_state = fields.Selection(
        [("not_paid", "Not Paid"), ("in_payment", "In Payment"),
         ("paid", "Paid"), ("partial", "Partially Paid"),
         ("reversed", "Reversed"), ("blocked", "Blocked"),
         ("invoicing_legacy", "Invoicing App Legacy")],
        string="Payment Status", readonly=True,
        help="Payment status of the invoice.",
    )
    amount_billed = fields.Float(string="Billed", readonly=True,
                                 aggregator="sum",
        help="Total amount of the invoice.",
    )
    amount_collected = fields.Float(string="Collected", readonly=True,
                                    aggregator="sum",
        help="Part of the invoice that has already been paid.",
    )
    amount_pending = fields.Float(string="Pending", readonly=True,
                                  aggregator="sum",
        help="Part of the invoice that is still unpaid.",
    )
    amount_overdue = fields.Float(string="Overdue", readonly=True,
                                  aggregator="sum",
        help="Unpaid amount of invoices that are past their due date.",
    )

    def init(self):
        """Create the SQL view behind the exam fee collection report."""
        self.env.cr.execute("""
            CREATE OR REPLACE VIEW education_exam_report_fee AS (
                SELECT
                    am.id                               AS id,
                    am.exam_id                          AS exam_id,
                    am.partner_id                       AS partner_id,
                    am.company_id                       AS company_id,
                    am.invoice_date                     AS invoice_date,
                    am.invoice_date_due                 AS invoice_date_due,
                    am.payment_state                    AS payment_state,
                    am.amount_total_signed              AS amount_billed,
                    am.amount_total_signed
                        - am.amount_residual_signed     AS amount_collected,
                    am.amount_residual_signed           AS amount_pending,
                    CASE
                        WHEN am.payment_state IN ('not_paid', 'partial')
                             AND am.invoice_date_due < CURRENT_DATE
                        THEN am.amount_residual_signed
                        ELSE 0
                    END                                 AS amount_overdue
                FROM account_move am
                WHERE am.move_type = 'out_invoice'
                  AND am.state = 'posted'
                  AND am.exam_id IS NOT NULL
            )
        """)
