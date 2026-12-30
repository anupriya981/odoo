# -*- coding: utf-8 -*-
###############################################################################
#
#    Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2026-TODAY Cybrosys Technologies(<https://www.cybrosys.com>).
#    Author: Cybrosys Techno Solutions(<https://www.cybrosys.com>)
#
#    This program is under the terms of the Odoo Proprietary License v1.0 (OPL-1)
#
###############################################################################
"""
education_lms — LMS Quiz Portal Controller
==========================================
Dedicated controller for quiz taking, question evaluation, scoring,
and attempt results.

URL scheme:
    /lms/quiz/<id>                     — render interactive quiz form
    /lms/quiz/<id>/submit              — POST: grade questions & record attempt
    /lms/quiz/<id>/result/<attempt_id> — display score, passed/failed & attempt history
"""
import json
from odoo import http
from odoo.http import request


class LmsQuizController(http.Controller):
    """Separate controller dedicated exclusively to quiz handling."""

    def _get_student_for_user(self):
        """Resolve the student's education.enrollment record directly
        from the portal user's partner."""
        partner = request.env.user.partner_id
        edu_enrs = request.env["education.enrollment"].sudo().search([
            ("student_partner_id", "=", partner.id),
            ("state", "=", "active"),
        ])
        return (edu_enrs.filtered(lambda e: e.state == "active") or edu_enrs)[:1]

    # -- 1. Take Quiz -----------------------------------------------------

    @http.route(["/lms/quiz/<int:quiz_id>"], type="http",
                auth="user", website=True)
    def lms_quiz_take(self, quiz_id, **kw):
        """Render the interactive quiz taking page."""
        quiz = request.env["edu.lms.quiz"].sudo().browse(quiz_id)
        if not quiz.exists():
            return request.redirect("/lms")

        course_id = kw.get("course_id") or (quiz.course_id.id if quiz.course_id else "")
        student = self._get_student_for_user()

        attempts = []
        if student:
            attempts = request.env["edu.lms.quiz.attempt"].sudo().search([
                ("quiz_id", "=", quiz.id),
                ("student_id", "=", student.id),
            ], order="attempt_date desc")

        max_reached = bool(quiz.max_attempts and len(attempts) >= quiz.max_attempts)

        return request.render(
            "education_lms.lms_portal_quiz_take",
            {
                "quiz": quiz,
                "course": quiz.course_id,
                "questions": quiz.question_ids.sorted("sequence"),
                "course_id": course_id,
                "attempts": attempts,
                "max_reached": max_reached,
                "page_name": "lms_quiz_take",
            },
        )

    # -- 2. Submit Quiz Answers -------------------------------------------

    @http.route(["/lms/quiz/<int:quiz_id>/submit"], type="http",
                auth="user", website=True, methods=["POST"])
    def lms_quiz_submit(self, quiz_id, **kw):
        """Evaluate submitted quiz answers, save attempt record, and redirect to result."""
        quiz = request.env["edu.lms.quiz"].sudo().browse(quiz_id)
        if not quiz.exists():
            return request.redirect("/lms")

        course_id = kw.get("course_id") or (quiz.course_id.id if quiz.course_id else "")
        student = self._get_student_for_user()
        if not student:
            return request.redirect("/lms/my")

        previous_attempts = request.env["edu.lms.quiz.attempt"].sudo().search([
            ("quiz_id", "=", quiz.id),
            ("student_id", "=", student.id),
        ])
        if quiz.max_attempts and len(previous_attempts) >= quiz.max_attempts:
            return request.redirect(
                "/lms/quiz/%d?course_id=%s" % (quiz_id, course_id))

        # Grade questions
        score = 0.0
        submitted_answers = {}

        for question in quiz.question_ids:
            field_name = "q_%d" % question.id
            ans_val = kw.get(field_name, "").strip()
            submitted_answers[str(question.id)] = ans_val

            if question.question_type == "mcq":
                if ans_val and question.mcq_answer and str(question.mcq_answer.id) == ans_val:
                    score += question.marks
            elif question.question_type == "true_false":
                expected = (question.fill_blank_answer or "true").strip().lower()
                if ans_val.lower() == expected:
                    score += question.marks
            elif question.question_type == "fill_blank":
                expected = (question.fill_blank_answer or "").strip().lower()
                if ans_val.lower() == expected:
                    score += question.marks

        # Create attempt
        attempt = request.env["edu.lms.quiz.attempt"].sudo().create({
            "student_id": student.id,
            "quiz_id": quiz.id,
            "answers": json.dumps(submitted_answers),
            "score": score,
            "attempt_number": len(previous_attempts) + 1,
        })

        return request.redirect(
            "/lms/quiz/%d/result/%d?course_id=%s" % (
                quiz.id, attempt.id, course_id
            )
        )

    # -- 3. Quiz Result ---------------------------------------------------

    @http.route(["/lms/quiz/<int:quiz_id>/result/<int:attempt_id>"], type="http",
                auth="user", website=True)
    def lms_quiz_result(self, quiz_id, attempt_id, **kw):
        """Display quiz attempt result score and pass/fail summary."""
        quiz = request.env["edu.lms.quiz"].sudo().browse(quiz_id)
        attempt = request.env["edu.lms.quiz.attempt"].sudo().browse(attempt_id)

        if not quiz.exists() or not attempt.exists():
            return request.redirect("/lms/my")

        course_id = kw.get("course_id") or (quiz.course_id.id if quiz.course_id else "")

        all_attempts = request.env["edu.lms.quiz.attempt"].sudo().search([
            ("quiz_id", "=", quiz.id),
            ("student_id", "=", attempt.student_id.id),
        ], order="attempt_date desc")

        can_retake = bool(
            not quiz.max_attempts or len(all_attempts) < quiz.max_attempts
        )

        return request.render(
            "education_lms.lms_portal_quiz_result",
            {
                "quiz": quiz,
                "course": quiz.course_id,
                "attempt": attempt,
                "all_attempts": all_attempts,
                "can_retake": can_retake,
                "course_id": course_id,
                "page_name": "lms_quiz_result",
            },
        )
