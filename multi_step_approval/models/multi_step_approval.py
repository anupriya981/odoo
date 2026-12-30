# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import UserError


class MultiStepApproval(models.Model):
    _name = 'multi.step.approval'
    _description = 'Multi Step Approval'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(
        string='Reference',
        required=True,
        tracking=True,
    )
    description = fields.Text(
        string='Description',
    )
    state = fields.Selection([
        ('draft', 'Draft'),
        ('manager', 'Manager Approval'),
        ('finance', 'Finance Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ], default='draft', string='Status', tracking=True)

    manager_id = fields.Many2one(
        'res.users',
        string='Manager',
        required=True,
        tracking=True,
    )
    finance_manager_id = fields.Many2one(
        'res.users',
        string='Finance Manager',
        required=True,
        tracking=True,
    )
    # request_date = fields.Date(
    #     string='Request Date',
    #     default=fields.Date.today,
    # )
    # approved_date = fields.Date(
    #     string='Approved Date',
    #     readonly=True,
    # )

    # def action_submit(self):
        # """Submit request to Manager for approval and notify manager."""
        # for rec in self:
        #     if not rec.manager_id:
        #         raise UserError(_('Please set a Manager before submitting.'))
        #     rec.state = 'manager'
        #     rec.send_approval_email(
        #         rec.manager_id.partner_id.email,
        #         approver_name=rec.manager_id.name,
        #         stage='Manager',
        #     )

    def action_manager_approve(self):
        """Manager approves → move to Finance Approval and notify finance manager."""
        # for rec in self:
        #     if not rec.finance_manager_id:
        #         raise UserError(
        #             _('Please set a Finance Manager before approving.')
        #         )
        self.state = 'finance'
        self.send_approval_email(
                self.finance_manager_id.partner_id.email,
                approver_name=self.finance_manager_id.name,
                stage='Finance',
            )

    def action_finance_approve(self):
        """Finance manager approves → request fully approved."""
        # for rec in self:
        self.state = 'approved'

    # def action_reject(self):
    #     """Reject the approval request from any active stage."""
    #     for rec in self:
    #         if rec.state in ('draft', 'approved', 'rejected'):
    #             raise UserError(
    #                 _('You can only reject a request that is pending approval.')
    #             )
    #         rec.state = 'rejected'
    #
    # def action_reset_to_draft(self):
    #     """Reset a rejected request back to draft."""
    #     for rec in self:
    #         if rec.state != 'rejected':
    #             raise UserError(
    #                 _('Only rejected requests can be reset to draft.')
    #             )
    #         rec.state = 'draft'
    #         rec.approved_date = False

    def send_approval_email(self, email_to, approver_name='', stage=''):
        """Retrieve the email template and send a notification to the next approver."""
        self.ensure_one()
        template = self.env.ref(
            'multi_step_approval.email_template_multi_step_approval',
            raise_if_not_found=False,
        )
        if template:
            template.send_mail(
                self.id,
                force_send=True,
                email_values={'email_to': email_to},
            )
