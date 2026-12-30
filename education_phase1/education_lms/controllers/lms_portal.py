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
education_lms — LMS Portal Controller
======================================
URL scheme:
    /lms                      — course catalog (all published courses)
    /lms/course/<id>          — course detail (public)
    /lms/my                   — student's accessible courses
    /lms/my/<course_id>       — course detail (lessons, quizzes, attempts)

Access rules (program-based):
    • Course has program_id set → only students whose education.enrollment
      program matches can see/access the course in portal.
    • Course has NO program_id  → all logged-in students can see/access it.
"""
from odoo import http
from odoo.addons.portal.controllers.portal import CustomerPortal
from odoo.http import request


class LmsPortal(CustomerPortal):
    """LMS self-service portal for students."""

    # -- Portal Home counter -----------------------------------------------

    def _prepare_home_portal_values(self, counters):
        """Add LMS course count to the portal home page."""
        values = super()._prepare_home_portal_values(counters)
        if "lms_course_count" in counters:
            count = 0
            partner = request.env.user.partner_id
            edu_enrs = request.env["education.enrollment"].sudo().search([
                ("student_partner_id", "=", partner.id),
                ("state", "=", "active"),
            ])
            if edu_enrs:
                program_ids = edu_enrs.mapped("program_id").ids
                count = request.env["education.lms.course"].sudo().search_count([
                    ("state", "=", "published"),
                    "|",
                    ("program_id", "=", False),
                    ("program_id", "in", program_ids),
                ])
            faculty = self._get_faculty_employee()
            if faculty:
                count += request.env["education.lms.course"].sudo().search_count([
                    ("teacher_ids", "in", faculty.id),
                ])
            values["lms_course_count"] = count
        return values

    # -- Helpers ----------------------------------------------------------

    def _get_student_edu_enrollments(self):
        """Return active education.enrollment records for the logged-in
        student."""
        partner = request.env.user.partner_id
        return request.env["education.enrollment"].sudo().search([
            ("student_partner_id", "=", partner.id),
            ("state", "=", "active"),
        ])

    def _get_faculty_employee(self):
        """Return the hr.employee record if current user is faculty/teacher."""
        return request.env["hr.employee"].sudo().search([
            ("user_id", "=", request.env.user.id),
        ], limit=1)

    def _get_accessible_courses(self, edu_enrollments):
        """Return published courses accessible to the student based on
        program membership.

        • Course.program_id matches any of the student's enrollment programs
          → accessible.
        • Course.program_id is empty → accessible to all students.
        """
        if not edu_enrollments:
            return request.env["education.lms.course"].sudo()
        program_ids = edu_enrollments.mapped("program_id").ids
        return request.env["education.lms.course"].sudo().search([
            ("state", "=", "published"),
            "|",
            ("program_id", "=", False),
            ("program_id", "in", program_ids),
        ], order="title asc")

    def _can_access_course(self, course, edu_enrollments):
        """Check if a student can access a specific course."""
        if not edu_enrollments:
            return False
        if not course.program_id:
            return True  # No program restriction — all students can access
        student_program_ids = edu_enrollments.mapped("program_id").ids
        return course.program_id.id in student_program_ids

    # -- Course Catalog ---------------------------------------------------

    @http.route(["/lms", "/lms/page/<int:page>"], type="http",
                auth="public", website=True)
    def lms_course_catalog(self, page=1, search="", category_id=None, **kw):
        """Published course catalog with optional search and category filter."""
        Course = request.env["education.lms.course"].sudo()
        Category = request.env["edu.lms.course.category"].sudo()

        domain = [("state", "=", "published")]
        if search:
            domain += [("title", "ilike", search)]
        if category_id:
            try:
                domain += [("category_id", "=", int(category_id))]
            except (ValueError, TypeError):
                pass

        courses = Course.search(domain, order="title asc")
        categories = Category.search([], order="name asc")

        # Determine which courses the student has access to
        accessible_course_ids = set()
        if not request.env.user._is_public():
            edu_enrs = self._get_student_edu_enrollments()
            if edu_enrs:
                accessible = self._get_accessible_courses(edu_enrs)
                accessible_course_ids = set(accessible.ids)

        return request.render(
            "education_lms.lms_portal_catalog",
            {
                "courses": courses,
                "categories": categories,
                "search": search,
                "category_id": int(category_id) if category_id else None,
                "accessible_course_ids": accessible_course_ids,
                "page_name": "lms_catalog",
            },
        )

    # -- Course Detail (public) -------------------------------------------

    @http.route(["/lms/course/<int:course_id>"], type="http",
                auth="public", website=True, methods=["GET"])
    def lms_course_detail(self, course_id, **kw):
        """Show course info, lessons, quizzes. No enroll action needed."""
        course = request.env["education.lms.course"].sudo().search([
            ("id", "=", course_id),
            ("state", "=", "published"),
        ], limit=1)

        if not course:
            return request.redirect("/lms")

        has_access = False
        if not request.env.user._is_public():
            edu_enrs = self._get_student_edu_enrollments()
            has_access = self._can_access_course(course, edu_enrs)

        return request.render(
            "education_lms.lms_portal_course_detail",
            {
                "course": course,
                "lessons": course.lesson_ids.sorted("sequence"),
                "quizzes": course.quiz_ids,
                "has_access": has_access,
                "error": kw.get("error", ""),
                "page_name": "lms_course_detail",
            },
        )

    # -- My Courses -------------------------------------------------------

    @http.route(["/lms/my"], type="http", auth="user", website=True)
    def lms_my_courses(self, **kw):
        """Show courses accessible to the student (program-based) and
        courses taught by faculty."""
        edu_enrs = self._get_student_edu_enrollments()
        accessible_courses = self._get_accessible_courses(edu_enrs)

        faculty = self._get_faculty_employee()
        taught_courses = request.env["education.lms.course"].sudo().search([
            ("teacher_ids", "in", faculty.id),
        ], order="title asc") if faculty else request.env["education.lms.course"]

        return request.render(
            "education_lms.lms_portal_my_courses",
            {
                "courses": accessible_courses,
                "taught_courses": taught_courses,
                "is_faculty": bool(faculty),
                "page_name": "lms_my_courses",
            },
        )

    # -- Course Detail (student) ------------------------------------------

    @http.route(["/lms/my/<int:course_id>"], type="http",
                auth="user", website=True)
    def lms_course_detail_student(self, course_id, **kw):
        """Detail view: course info, lesson list, quiz list with attempts."""
        course = request.env["education.lms.course"].sudo().browse(course_id)
        if not course.exists() or course.state != "published":
            return request.redirect("/lms/my")

        edu_enrs = self._get_student_edu_enrollments()
        if not self._can_access_course(course, edu_enrs):
            return request.redirect("/lms/my")

        # Get the student's education.enrollment for quiz attempts lookup
        student = (
            edu_enrs.filtered(lambda e: e.state == "active") or edu_enrs
        )[:1]

        # Map quiz attempts per quiz
        quiz_attempts_map = {}
        if student and course.quiz_ids:
            attempts = request.env["edu.lms.quiz.attempt"].sudo().search([
                ("student_id", "=", student.id),
                ("quiz_id", "in", course.quiz_ids.ids),
            ], order="attempt_date desc")
            for att in attempts:
                quiz_attempts_map.setdefault(att.quiz_id.id, []).append(att)

        return request.render(
            "education_lms.lms_portal_enrollment_detail",
            {
                "course": course,
                "lessons": course.lesson_ids.sorted("sequence"),
                "quizzes": course.quiz_ids,
                "quiz_attempts_map": quiz_attempts_map,
                "student": student,
                "page_name": "lms_enrollment_detail",
            },
        )
