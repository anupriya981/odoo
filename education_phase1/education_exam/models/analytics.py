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

from odoo import fields, models


class EduAnalyticsExamPassRate(models.Model):
    """Exam pass / fail counts grouped by exam + class."""

    _name = "education.analytics.exam.pass.rate"
    _description = "Exam Pass Rate Analytics"
    _auto = False
    _rec_name = "exam_name"
    _order = "exam_name"

    exam_name = fields.Char(
        string="Exam",
        readonly=True,
        help="Name of the examination.",
    )
    exam_type = fields.Char(
        string="Exam Type",
        readonly=True,
        help="Type of the examination (unit test, mid-term, final, practical "
             "or supplementary).",
    )
    class_name = fields.Char(
        string="Class",
        readonly=True,
        help="Class / section the results belong to.",
    )
    total_students = fields.Integer(string="Total Students", readonly=True,
                                    aggregator="sum",
        help="Number of result lines counted: one per student and subject.",
    )
    passed_count = fields.Integer(string="Passed", readonly=True,
                                  aggregator="sum",
        help="Number of result lines with a Pass result.",
    )
    failed_count = fields.Integer(string="Failed", readonly=True,
                                  aggregator="sum",
        help="Number of result lines with a Fail result.",
    )
    pass_rate = fields.Float(string="Pass Rate (%)", readonly=True,
                             aggregator="avg",
        help="Passed result lines as a percentage of all result lines "
             "(Passed / Total x 100).",
    )

    def init(self):
        """Create the SQL view behind the exam pass rate report."""
        self.env.cr.execute("""
                            CREATE
                            OR REPLACE VIEW 
                            education_analytics_exam_pass_rate AS (
                SELECT
                    ROW_NUMBER() OVER ()            AS id,
                    ex.name                         AS exam_name,
                    ex.exam_type                    AS exam_type,
                    ec.name                         AS class_name,
                    COUNT(er.id)                    AS total_students,
                    COUNT(er.id) FILTER (
                        WHERE er.pass_fail = 'pass'
                    )                               AS passed_count,
                    COUNT(er.id) FILTER (
                        WHERE er.pass_fail = 'fail'
                    )                               AS failed_count,
                    CASE
                        WHEN COUNT(er.id) = 0 THEN 0
                        ELSE ROUND(
                            COUNT(er.id) FILTER (
                                WHERE er.pass_fail = 'pass'
                            ) * 100.0 / COUNT(er.id),
                            2
                        )
                    END                             AS pass_rate
                FROM education_exam_result er
                JOIN education_exam ex
                    ON ex.id = er.exam_id
                LEFT JOIN education_class ec
                    ON ec.id = er.class_id
                GROUP BY
                    ex.name,
                    ex.exam_type,
                    ec.name
            )
                            """)
