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
"""Data provider for the printable Exam Analysis Report."""

from collections import Counter, defaultdict

from odoo import api, models


class ReportExamAnalysis(models.AbstractModel):
    """Builds the figures shown on the Exam Analysis PDF.

    Published results are used. When an exam has no published result yet,
    all results are used and the report is marked as provisional.
    """

    _name = "report.education_exam.report_exam_analysis_template"
    _description = "Exam Analysis Report"

    @api.model
    def _get_report_values(self, docids, data=None):
        """Collect the analysis figures of each exam being printed."""
        exams = self.env["education.exam"].browse(docids)
        return {
            "doc_ids": docids,
            "doc_model": "education.exam",
            "docs": exams,
            "analysis": {exam.id: self._analyse(exam) for exam in exams},
        }

    # ── Helpers ───────────────────────────────────────────────────────────
    @staticmethod
    def _is_absent(result):
        """Tell whether a result is an absence."""
        return bool(result.absent) or result.pass_fail == "absent"

    def _stats(self, results):
        """Appeared / pass / fail / absent figures for a set of results."""
        appeared = results.filtered(lambda r: not self._is_absent(r))
        passed = len(appeared.filtered(lambda r: r.pass_fail == "pass"))
        failed = len(appeared.filtered(lambda r: r.pass_fail == "fail"))
        percentages = appeared.mapped("percentage")
        return {
            "total": len(results),
            "appeared": len(appeared),
            "absent": len(results) - len(appeared),
            "passed": passed,
            "failed": failed,
            "pass_rate": round(passed * 100.0 / len(appeared), 1)
            if appeared else 0.0,
            "average": round(sum(percentages) / len(percentages), 1)
            if percentages else 0.0,
            "highest": round(max(percentages), 1) if percentages else 0.0,
            "lowest": round(min(percentages), 1) if percentages else 0.0,
        }

    def _analyse(self, exam):
        """All the figures of one exam's analysis report.

        Published results are used. When none is published yet, every result
        is used and the report is marked provisional.
        """
        results = exam.result_ids.filtered(lambda r: r.state == "published")
        provisional = not results
        if provisional:
            results = exam.result_ids

        exam_types = dict(exam._fields["exam_type"].selection)
        return {
            "exam_type": exam_types.get(exam.exam_type, ""),
            "provisional": provisional,
            "overall": self._stats(results),
            "students": self._student_summary(results),
            "classes": self._class_breakdown(results),
            "grades": self._grade_distribution(exam, results),
            "toppers": self._toppers(results),
            "reevaluations": self._reevaluation_summary(results),
        }

    def _student_summary(self, results):
        """Students passed, failed or absent only, and the overall pass rate.
        """
        per_student = defaultdict(lambda: {"fail": False, "absent": False})
        for res in results:
            row = per_student[res.enrollment_id.id]
            row["absent"] |= self._is_absent(res)
            row["fail"] |= (res.pass_fail == "fail"
                            and not self._is_absent(res))
        failed = sum(1 for r in per_student.values() if r["fail"])
        absent_only = sum(1 for r in per_student.values()
                          if r["absent"] and not r["fail"])
        total = len(per_student)
        passed = total - failed - absent_only
        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "absent": absent_only,
            "pass_rate": round(passed * 100.0 / total, 1) if total else 0.0,
        }

    def _class_breakdown(self, results):
        """Subject-wise statistics of each class, sorted by class name."""
        by_class = defaultdict(lambda: self.env["education.exam.result"])
        for res in results:
            by_class[res.class_id.id] |= res
        classes = []
        for class_id, class_results in by_class.items():
            klass = self.env["education.class"].browse(class_id)
            subjects = []
            for subject in class_results.mapped("subject_id").sorted("name"):
                row = self._stats(
                    class_results.filtered(lambda r: r.subject_id == subject))
                row["name"] = subject.name
                subjects.append(row)
            classes.append({
                "name": klass.display_name if klass else "No class",
                "overall": self._stats(class_results),
                "subjects": subjects,
            })
        return sorted(classes, key=lambda c: c["name"])

    def _grade_distribution(self, exam, results):
        """Number and share of results per grade, in grading system order."""
        appeared = results.filtered(lambda r: not self._is_absent(r))
        counts = Counter(g or "—" for g in appeared.mapped("grade"))
        ordered = [line.name for line in
                   exam.grade_system_id.line_ids.sorted("sequence")]
        ordered += sorted(g for g in counts if g not in ordered)
        total = sum(counts.values())
        return [{
            "grade": grade,
            "count": counts[grade],
            "percent": round(counts[grade] * 100.0 / total, 1)
            if total else 0.0,
        } for grade in ordered if counts.get(grade)]

    def _toppers(self, results, limit=10):
        """Best students among those who passed every subject (max.
        ``limit``).
        """
        per_student = {}
        for res in results:
            row = per_student.setdefault(res.enrollment_id.id, {
                "name": res.student_name or "",
                "class": res.class_id.display_name or "",
                "marks": 0.0, "max": 0.0, "clean": True,
            })
            row["marks"] += res.marks_obtained
            row["max"] += res.max_marks
            if self._is_absent(res) or res.pass_fail != "pass":
                row["clean"] = False
        ranked = sorted(
            (r for r in per_student.values() if r["clean"] and r["max"]),
            key=lambda r: r["marks"] / r["max"], reverse=True)[:limit]
        return [{
            "rank": index + 1,
            "name": row["name"],
            "class": row["class"],
            "marks": round(row["marks"], 1),
            "max": round(row["max"], 1),
            "percent": round(row["marks"] * 100.0 / row["max"], 1),
        } for index, row in enumerate(ranked)]

    def _reevaluation_summary(self, results):
        """Revaluation requests of the results, counted by status."""
        requests = results.mapped("reevaluation_ids")
        counts = Counter(requests.mapped("state"))
        return {
            "total": len(requests),
            "pending": counts.get("pending", 0),
            "approved": counts.get("approved", 0),
            "revaluated": counts.get("revaluated", 0),
            "rejected": counts.get("rejected", 0),
        }
