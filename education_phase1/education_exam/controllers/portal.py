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
from datetime import datetime
from urllib.parse import urlencode

from odoo import fields, http, _
from odoo.addons.portal.controllers.portal import CustomerPortal
from odoo.http import content_disposition, request


class ExamPortal(CustomerPortal):
    """Customer Portal controller for Examinations, Results,
    and Revaluations."""

    def _prepare_home_portal_values(self, counters):
        """Inject counters for exam results and scheduled examinations."""
        values = super()._prepare_home_portal_values(counters)
        partner = request.env.user.partner_id

        if "exam_result_count" in counters:
            values["exam_result_count"] = request.env[
                "education.exam.result"].sudo().search_count([
                ("enrollment_id.student_partner_id", "=", partner.id),
                ("exam_id.state", "in", ["result_published", "closed"]),
            ])

        if "scheduled_exam_count" in counters:
            enrollments = request.env["education.enrollment"].sudo().search([
                ("student_partner_id", "=", partner.id),
                ("state", "=", "active"),
            ])
            class_ids = enrollments.mapped("class_id").ids
            values["scheduled_exam_count"] = request.env[
                "education.exam"].sudo().search_count([
                ("class_ids", "in", class_ids),
                ("state", "in",
                 ["scheduled", "ongoing", "valuation", "result_published"]),
            ]) if class_ids else 0

        return values

    # ── Scheduled Examinations ────────────────────────────────────────────

    @http.route(["/my/examinations"], type="http", auth="user", website=True)
    def portal_my_examinations(self, **kw):
        """List the exams of the classes the logged-in student belongs to."""
        partner = request.env.user.partner_id
        enrollments = request.env["education.enrollment"].sudo().search([
            ("student_partner_id", "=", partner.id),
        ])
        class_ids = enrollments.mapped("class_id").ids

        exams = request.env["education.exam"].sudo().search([
            ("class_ids", "in", class_ids),
            ("state", "in",
             ["scheduled", "ongoing", "valuation", "result_published"]),
        ], order="date_from desc, id asc") if class_ids else request.env[
            "education.exam"]

        seating = request.env["education.exam.seating"].sudo().search([
            ("enrollment_id", "in", enrollments.ids),
            ("exam_id", "in", exams.ids),
        ])
        seating_map = {s.exam_id.id: s for s in seating}

        enrollment_ids_set = set(enrollments.ids)
        registration_map = {
            exam.id: bool(enrollment_ids_set.intersection(
                exam.registered_enrollment_ids.ids))
            for exam in exams
        }

        return request.render(
            "education_exam.portal_my_examinations",
            {
                "exams": exams,
                "seating_map": seating_map,
                "page_name": "examinations",
                "registration_map": registration_map,
            },
        )

    @http.route(["/my/exam/register/<int:exam_id>"], type="http", auth="user",
                website=True)
    def portal_exam_registration(self, exam_id, **kw):
        """Show the registration page of an exam."""
        exam = request.env["education.exam"].sudo().browse(exam_id)
        if not exam.exists():
            return request.redirect("/my/examinations")
        return request.render(
            "education_exam.portal_exam_register",
            {"exam": exam, "page_name": "registration_page"}
        )

    @http.route(
        ["/my/exam/register/<int:exam_id>/generate_payment_url"],
        type="http",
        auth="user",
        methods=["POST", "GET"],
        website=True,
        csrf=True,
    )
    def portal_exam_register_generate_payment_url(self, exam_id, **kw):
        """Invoice the exam fee, register the student and open the payment
        page.

        The student needs an active enrollment; otherwise the student is sent
        back to the exam list.
        """
        exam = request.env["education.exam"].sudo().browse(exam_id)
        if not exam.exists():
            return request.redirect("/my/examinations")

        partner = request.env.user.partner_id
        enrollment = request.env["education.enrollment"].sudo().search([
            ("student_partner_id", "=", partner.id),
            ("state", "=", "active"),
        ], limit=1)
        if not enrollment:
            return request.redirect("/my/examinations")

        product = request.env.ref(
            "education_financial_management.product_fee_exam",
            raise_if_not_found=False)

        invoice = request.env["account.move"].sudo().create({
            "move_type": "out_invoice",
            "invoice_type": 'exam_fee',
            "invoice_date": fields.Date.today(),
            "partner_id": partner.id,
            "invoice_line_ids": [fields.Command.create({
                "product_id": product.id if product else False,
                "name": _("Exam Fee: %s", exam.name),
                "quantity": 1,
                "price_unit": exam.exam_fee,
            })],
        })
        invoice.action_post()

        exam.write({
            "invoice_ids": [fields.Command.link(invoice.id)],
            "registered_enrollment_ids": [fields.Command.link(enrollment.id)],
        })

        return request.redirect(invoice.get_portal_url(
            anchor="portal_pay",
            query_string="&payment=True"))

    @http.route(["/my/exam/admit_card/<int:exam_id>"], type="http",
                auth="user", website=True)
    def portal_exam_admit_card(self, exam_id, **kw):
        """Show the admit card of the logged-in student for an exam."""
        partner = request.env.user.partner_id
        enrollments = request.env["education.enrollment"].sudo().search([
            ("student_partner_id", "=", partner.id),
            ("state", "=", "active"),
        ])
        seating = request.env["education.exam.seating"].sudo().search([
            ("exam_id", "=", exam_id),
            ("enrollment_id", "in", enrollments.ids),
        ], limit=1)

        if not seating:
            return request.redirect("/my/examinations")

        pdf, _ = request.env["ir.actions.report"].sudo()._render_qweb_pdf(
            "education_exam.action_report_admit_card",
            [seating.id],
        )
        filename = f"Admit_Card_{seating.student_name or 'Student'}.pdf"
        headers = [
            ("Content-Type", "application/pdf"),
            ("Content-Length", len(pdf)),
            ("Content-Disposition", content_disposition(filename)),
        ]
        return request.make_response(pdf, headers=headers)

    # ── Examination Results & Revaluation ─────────────────────────────────

    @http.route(["/my/exam/results"], type="http", auth="user", website=True)
    def portal_my_exam_results(self, **kw):
        """List the published results of the logged-in student, exam by exam.
        """
        partner = request.env.user.partner_id
        results = request.env["education.exam.result"].sudo().search([
            ("enrollment_id.student_partner_id", "=", partner.id),
            ("exam_id.state", "in", ["result_published", "closed"]),
        ])

        exams = results.mapped("exam_id")
        now = fields.Datetime.now()
        exam_summaries = []

        for exam in exams:
            exam_res = results.filtered(lambda r: r.exam_id == exam)

            def _get_published_marks(res):
                """Marks as published: the original ones when edited since."""
                if res.state == "draft" and res.history_ids:
                    return res.history_ids.sorted("id")[0].old_marks
                return res.marks_obtained

            total_obt = sum(_get_published_marks(r) for r in exam_res)
            total_max = sum(exam_res.mapped("max_marks"))
            pct = (total_obt / total_max * 100.0) if total_max else 0.0
            has_failed = any(
                (_get_published_marks(
                    r) < r.pass_marks if r.pass_marks else False)
                for r in exam_res
            )
            has_under_reval = any(r.state == "draft" for r in exam_res)

            pub_dates = [r.published_at for r in exam_res if r.published_at]
            if exam.published_at:
                pub_dates.append(exam.published_at)
            latest_pub = max(pub_dates) if pub_dates else (
                    exam.write_date or False)

            is_recent_publish = bool(latest_pub and 0 <= (
                    now - latest_pub).total_seconds() / 86400.0 <= 7)

            all_histories = exam_res.mapped("history_ids")
            has_revaluation = bool(
                all_histories
                or any(req.state in ("approved", "revaluated") for req in
                       exam_res.mapped("reevaluation_ids"))
            )

            exam_summaries.append({
                "exam": exam,
                "subject_count": len(exam_res),
                "total_obtained": total_obt,
                "total_max": total_max,
                "percentage": pct,
                "has_failed": has_failed,
                "has_under_reval": has_under_reval,
                "published_at": latest_pub,
                "is_new": bool(is_recent_publish or has_revaluation),
                "has_revaluation": has_revaluation,
            })

        min_dt = datetime.min
        exam_summaries.sort(
            key=lambda item: (
                item["published_at"] or min_dt,
                item["exam"].write_date or min_dt,
                item["exam"].id or 0,
            ),
            reverse=True,
        )

        return request.render(
            "education_exam.portal_my_exam_results",
            {
                "exams": [item["exam"] for item in exam_summaries],
                "exam_summaries": exam_summaries,
                "results": results,
                "reval_success": kw.get("reval_success"),
                "reval_error": kw.get("reval_error"),
                "page_name": "exam_results",
            },
        )

    @http.route(
        ["/my/exam/result/<int:exam_id>", "/my/exam/results/<int:exam_id>"],
        type="http",
        auth="user",
        website=True,
    )
    def portal_my_exam_result_detail(self, exam_id, **kw):
        """Show the student's published results of one exam."""
        partner = request.env.user.partner_id
        exam = request.env["education.exam"].sudo().browse(exam_id)
        if not exam.exists() or exam.state not in ["result_published",
                                                   "closed"]:
            return request.redirect("/my/exam/results")

        enrollments = request.env["education.enrollment"].sudo().search([
            ("student_partner_id", "=", partner.id),
        ])
        results = request.env["education.exam.result"].sudo().search([
            ("exam_id", "=", exam.id),
            ("enrollment_id", "in", enrollments.ids),
        ], order="subject_id asc, id asc")

        if not results:
            return request.redirect("/my/exam/results")

        revaluations = request.env[
            "education.exam.reevaluation.request"].sudo().search([
            ("enrollment_id.student_partner_id", "=", partner.id),
            ("result_id", "in", results.ids),
        ], order="id desc")

        reval_map = {}
        for rev in revaluations:
            if rev.result_id.id not in reval_map:
                reval_map[rev.result_id.id] = rev

        now = fields.Datetime.now()
        pub_dates = [r.published_at for r in results if r.published_at]
        if exam.published_at:
            pub_dates.append(exam.published_at)
        latest_pub = max(pub_dates) if pub_dates else (
                exam.write_date or False)
        is_recent_publish = bool(latest_pub and 0 <= (
                now - latest_pub).total_seconds() / 86400.0 <= 7)
        has_revaluation = bool(
            results.mapped("history_ids")
            or any(req.state in ("approved", "revaluated") for req in
                   results.mapped("reevaluation_ids"))
        )

        return request.render(
            "education_exam.portal_my_exam_result_detail",
            {
                "exam": exam,
                "results": results,
                "reval_map": reval_map,
                "is_new": bool(is_recent_publish or has_revaluation),
                "has_revaluation": has_revaluation,
                "reval_success": kw.get("reval_success"),
                "reval_error": kw.get("reval_error"),
                "page_name": "exam_result_detail",
            },
        )

    @http.route(
        ["/my/exam/revaluation/submit"],
        type="http",
        auth="user",
        methods=["POST"],
        website=True,
        csrf=True,
    )
    def portal_submit_revaluation(self, result_id=None, reason=None, **kw):
        """Submit a revaluation request for a result; a reason is required."""
        partner = request.env.user.partner_id
        if not result_id or not reason or not reason.strip():
            target_url = f"/my/exam/result/{result_id}" if result_id else \
                "/my/exam/results"
            query = urlencode({"reval_error": _("Reason is required")})
            return request.redirect(f"{target_url}?{query}")

        try:
            parsed_result_id = int(result_id)
        except (ValueError, TypeError):
            query = urlencode({"reval_error": _("Invalid result selection")})
            return request.redirect(f"/my/exam/results?{query}")

        result = request.env["education.exam.result"].sudo().browse(
            parsed_result_id)
        if (not result.exists() or result.enrollment_id.student_partner_id !=
                partner):
            query = urlencode({"reval_error": _("Invalid result selection")})
            return request.redirect(f"/my/exam/results?{query}")

        exam_id = result.exam_id.id
        if result.exam_id.state == "closed":
            query = urlencode({"reval_error": _(
                "Revaluation cannot be requested for a closed examination")})
            return request.redirect(f"/my/exam/result/{exam_id}?{query}")

        existing_pending = request.env[
            "education.exam.reevaluation.request"].sudo().search([
            ("result_id", "=", result.id),
            ("state", "=", "pending"),
        ], limit=1)
        if existing_pending:
            query = urlencode({"reval_error": _(
                "A revaluation request is already pending for this subject")})
            return request.redirect(f"/my/exam/result/{exam_id}?{query}")

        request.env["education.exam.reevaluation.request"].sudo().create({
            "result_id": result.id,
            "reason": reason.strip(),
            "state": "pending",
        })

        return request.redirect(f"/my/exam/result/{exam_id}?reval_success=1")

    @http.route(["/my/exam/result/pdf/<int:exam_id>"], type="http",
                auth="user", website=True)
    def portal_exam_result_pdf(self, exam_id, **kw):
        """Download the student's result sheet of an exam as a PDF."""
        partner = request.env.user.partner_id
        enrollments = request.env["education.enrollment"].sudo().search([
            ("student_partner_id", "=", partner.id),
            ("state", "=", "active"),
        ])
        exam = request.env["education.exam"].sudo().browse(exam_id)
        if not exam.exists() or exam.state not in ["result_published",
                                                   "closed"]:
            return request.redirect("/my/exam/results")

        results = request.env["education.exam.result"].sudo().search([
            ("exam_id", "=", exam.id),
            ("enrollment_id", "in", enrollments.ids),
        ], order="subject_id asc, id asc")
        if not results:
            return request.redirect("/my/exam/results")

        enrollment = results[0].enrollment_id
        pdf, _ = request.env["ir.actions.report"].sudo()._render_qweb_pdf(
            "education_exam.action_report_individual_result",
            results.ids,
        )
        safe_student_name = (
            enrollment.student_name or "Student").replace(" ", "_")
        safe_exam_name = (exam.name or "Exam").replace(" ", "_")
        filename = f"Result_{safe_exam_name}_{safe_student_name}.pdf"

        headers = [
            ("Content-Type", "application/pdf"),
            ("Content-Length", len(pdf)),
            ("Content-Disposition", content_disposition(filename)),
        ]
        return request.make_response(pdf, headers=headers)

    @http.route(["/my/exam/result/single/pdf/<int:result_id>"], type="http",
                auth="user", website=True)
    def portal_exam_single_result_pdf(self, result_id, **kw):
        """Download the PDF of one published result of the student."""
        partner = request.env.user.partner_id
        result = request.env["education.exam.result"].sudo().browse(result_id)
        if (not result.exists() or result.enrollment_id.student_partner_id !=
                partner or result.state != "published"):
            return request.redirect("/my/exam/results")

        pdf, _ = request.env["ir.actions.report"].sudo()._render_qweb_pdf(
            "education_exam.action_report_individual_result",
            [result.id],
        )
        safe_name = f"{result.student_name}_{result.subject_id.name}".replace(
            " ", "_")
        filename = f"Result_{safe_name}.pdf"

        headers = [
            ("Content-Type", "application/pdf"),
            ("Content-Length", len(pdf)),
            ("Content-Disposition", content_disposition(filename)),
        ]
        return request.make_response(pdf, headers=headers)
