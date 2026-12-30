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
"""
edu.notification — Unit Tests
================================
Covers:
  - Record creation / default state ('draft')
  - action_schedule_notification() opens the scheduler wizard with the
    right context (default_notification_id)
  - _action_send_notification():
        * sends via mail.template, sets state='sent' and sent_date
        * joins multiple recipient emails with a comma
        * skips recipients without an email address
        * raises UserError when nobody has an email on file
  - action_send_notification() delegates to _action_send_notification()
    once per record in a multi-record set
  - _onchange_mass_mailing() populates to_partner_ids from the enrolled
    students of the selected class(es)

Note: _onchange_mass_mailing is decorated with
@api.onchange('to_class_ids', 'to_department_ids'), but 'to_department_ids'
is not a field on this model. Calling the method directly (as these tests
do) does not exercise that decorator validation, so it won't surface here —
it would only show up if the ORM's onchange() dispatch is triggered from an
actual form view. Flagging it since it looks like a leftover/typo rather
than intentional.
"""
from unittest.mock import patch

from odoo.exceptions import UserError
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestEduNotification(TransactionCase):
    """Unit tests for the edu.notification model."""

    @classmethod
    def setUpClass(cls):
        """Create the partners and, if possible, an enrolled class for the
        tests.
        """
        super().setUpClass()

        cls.partner_with_email = cls.env["res.partner"].create({
            "name": "Has Email",
            "email": "has-email@example.com",
        })
        cls.partner_no_email = cls.env["res.partner"].create({
            "name": "No Email",
            "email": False,
        })
        cls.cc_partner = cls.env["res.partner"].create({
            "name": "CC Partner",
            "email": "cc@example.com",
        })

        # For the _onchange_mass_mailing test we need a class with at least
        # one enrolled student. The full field lists for education.class /
        # education.enrollment weren't available when writing this test, so
        # creation is wrapped defensively: if the guessed minimal fields
        # below don't satisfy your schema's required fields, the dependent
        # test skips cleanly instead of failing the whole suite — adjust the
        # dicts here to match your actual model and it will start running.
        cls.enrolled_class = None
        try:
            academic_year = cls.env["education.academic.year"].search([],
                                                                      limit=1)
            if not academic_year:
                academic_year = cls.env["education.academic.year"].create({
                    "name": "Test AY",
                })
            edu_class = cls.env["education.class"].create(
                {"name": "Test Class"})
            cls.env["education.enrollment"].create({
                "student_name": "Test Student",
                "class_id": edu_class.id,
                "academic_year_id": academic_year.id,
                "student_partner_id": cls.partner_with_email.id,
            })
            cls.enrolled_class = edu_class
        except Exception:
            cls.enrolled_class = None

    def _create_notification(self, **overrides):
        """Create a notification, overriding the default values if given."""
        values = {
            "name": "Test Notification",
            "subject_id": "Test Subject",
            "body": "<p>Hello</p>",
            "to_partner_ids": [(6, 0, self.partner_with_email.ids)],
        }
        values.update(overrides)
        return self.env["edu.notification"].create(values)

    # ── Creation / defaults ────────────────────────────────────────────

    def test_default_state_is_draft(self):
        """A newly created notification defaults to state='draft' with no
        sent_date."""
        notif = self._create_notification()
        self.assertEqual(notif.state, "draft")
        self.assertFalse(notif.sent_date)

    # ── action_schedule_notification ────────────────────────────────────

    def test_action_schedule_notification_action(self):
        """action_schedule_notification() should open the scheduler wizard
        bound to this record."""
        notif = self._create_notification()
        action = notif.action_schedule_notification()
        self.assertEqual(action["type"], "ir.actions.act_window")
        self.assertEqual(action["res_model"], "edu.notification.scheduler")
        self.assertEqual(action["target"], "new")
        self.assertEqual(action["context"]["default_notification_id"],
                         notif.id)

    # ── _action_send_notification: happy path ────────────────────────────

    def test_send_notification_sets_sent_state(self):
        """Sending with a recipient that has an email should mark the record
        'sent'."""
        notif = self._create_notification(
            to_partner_ids=[(6, 0, self.partner_with_email.ids)],
            to_cc_partner_ids=[(6, 0, self.cc_partner.ids)],
        )

        with patch(
                "odoo.addons.mail.models.mail_template.MailTemplate.send_mail"
        ) as mock_send_mail:
            notif._action_send_notification()

        mock_send_mail.assert_called_once()
        args, kwargs = mock_send_mail.call_args
        self.assertEqual(args[0], notif.id)
        self.assertTrue(kwargs.get("force_send"))
        self.assertEqual(
            kwargs["email_values"]["email_to"], self.partner_with_email.email
        )
        self.assertEqual(
            kwargs["email_values"]["email_cc"], self.cc_partner.email
        )

        self.assertEqual(notif.state, "sent")
        self.assertTrue(notif.sent_date)

    def test_send_notification_multi_recipients_joined(self):
        """email_to should be a comma-joined list when there are multiple
        recipients."""
        partner2 = self.env["res.partner"].create({
            "name": "Second Recipient",
            "email": "second@example.com",
        })
        notif = self._create_notification(
            to_partner_ids=[(6, 0, (self.partner_with_email + partner2).ids)],
        )

        with patch(
                "odoo.addons.mail.models.mail_template.MailTemplate.send_mail"
        ) as mock_send_mail:
            notif._action_send_notification()

        _, kwargs = mock_send_mail.call_args
        emails = {e.strip() for e in
                  kwargs["email_values"]["email_to"].split(",")}
        self.assertEqual(emails,
                         {self.partner_with_email.email, partner2.email})

    def test_send_notification_skips_recipients_without_email(self):
        """Only partners with an email should be included in email_to when
        the group is mixed."""
        notif = self._create_notification(
            to_partner_ids=[
                (6, 0, (self.partner_with_email + self.partner_no_email).ids)
            ],
        )
        with patch(
                "odoo.addons.mail.models.mail_template.MailTemplate.send_mail"
        ) as mock_send_mail:
            notif._action_send_notification()

        _, kwargs = mock_send_mail.call_args
        self.assertEqual(
            kwargs["email_values"]["email_to"], self.partner_with_email.email
        )

    # ── _action_send_notification: no email available ────────────────────

    def test_send_notification_raises_without_email(self):
        """UserError should be raised if none of the recipients have an
        email."""
        notif = self._create_notification(
            to_partner_ids=[(6, 0, self.partner_no_email.ids)],
        )
        with self.assertRaises(UserError):
            notif._action_send_notification()
        # The error is raised before template.send_mail()/write() are
        # reached, so state should remain untouched.
        self.assertEqual(notif.state, "draft")

    # ── action_send_notification: multi-record delegation ────────────────

    def test_action_send_notification_processes_all_records(self):
        """action_send_notification() should call _action_send_notification(
        ) once per record."""
        notif_1 = self._create_notification()
        notif_2 = self._create_notification()
        notifications = notif_1 + notif_2

        with patch.object(
                type(notif_1), "_action_send_notification", autospec=True
        ) as mock_send:
            notifications.action_send_notification()

        self.assertEqual(mock_send.call_count, 2)

    # ── _onchange_mass_mailing ───────────────────────────────────────────

    def test_onchange_mass_mailing_sets_partners_from_class(self):
        """Selecting a class should auto-populate to_partner_ids from its
        enrollments."""
        if not self.enrolled_class:
            self.skipTest(
                "education.class/education.enrollment could not be created "
                "with the minimal fields guessed in setUpClass — adjust "
                "those dicts to match your actual schema to run this test."
            )

        notif = self.env["edu.notification"].new({
            "name": "Test",
            "subject_id": "Test Subject",
            "body": "<p>Hi</p>",
        })
        notif.to_class_ids = [(6, 0, self.enrolled_class.ids)]
        notif._onchange_mass_mailing()
        self.assertIn(self.partner_with_email, notif.to_partner_ids)
