from odoo import fields, models, api, _


class ProjectInherit(models.Model):
    _inherit = 'project.project'

    cost_sheet_id = fields.Many2one('cost.sheet', string='Cost Sheet',
                                    related='sale_order_id.cost_sheet_id',
                                    readonly=True)
    estimated_hours = fields.Float(related='cost_sheet_id.total_hours',
                                   string='Budgeted Hours', store=True,
                                   readonly=True)
    amount_untaxed = fields.Monetary(related='sale_order_id.amount_untaxed',
                                     string='Amount', store=True,
                                     readonly=True)
    amount_tax = fields.Monetary(related='sale_order_id.amount_tax',
                                 string='Vat Amount', store=True,
                                 readonly=True)
    amount_total = fields.Monetary(related='sale_order_id.amount_total',
                                   string='Total Amount', store=True,
                                   readonly=True)
    invoice_type = fields.Selection(
        selection=[('combine', 'Combined'), ('individual', 'Separate')],
        string='Invoice Type', default='combine')
    name = fields.Char("Name", index='trigram', required=True, tracking=True,
                       readonly=True,
                       translate=True, default_export_compatible=True,
                       help="Name of your project. It can be anything you"
                            " want e.g. the name of a customer or a service.")
    privacy_visibility = fields.Selection([
        ('followers', 'Invited internal users'),
        ('employees', 'All internal users'),
        ('portal', 'Invited portal users and all internal users'),
    ],
        string='Visibility', required=True,
        default='followers',
        help="People to whom this project and its tasks will be visible.\n\n"
             "- Invited internal users: when following a project, internal users will get access to all of its tasks without distinction. "
             "Otherwise, they will only get access to the specific tasks they are following.\n "
             "A user with the project > administrator access right level can still access this project and its tasks, even if they are not explicitly part of the followers.\n\n"
             "- All internal users: all internal users can access the project and all of its tasks without distinction.\n\n"
             "- Invited portal users and all internal users: all internal users can access the project and all of its tasks without distinction.\n"
             "When following a project, portal users will get access to all of its tasks without distinction. Otherwise, they will only get access to the specific tasks they are following.\n\n"
             "When a project is shared in read-only, the portal user is redirected to their portal. They can view the tasks, but not edit them.\n"
             "When a project is shared in edit, the portal user is redirected to the kanban and list views of the tasks. They can modify a selected number of fields on the tasks.\n\n"
             "In any case, an internal user with no project access rights can still access a task, "
             "provided that they are given the corresponding URL (and that they are part of the followers if the project is private).")

    task_user_ids = fields.Many2many('res.users',
                                     compute='_compute_task_users',
                                     string='Members', store=True)
    total_invoiced = fields.Float(string='Total Invoiced',
                                  compute='_compute_total_invoiced',
                                  readonly=True)
    partner_id = fields.Many2one('res.partner', string='Customer',
                                 auto_join=True, tracking=True,
                                 readonly=True,
                                 domain="['|', ('company_id', '=', False), "
                                        "('company_id', '=', company_id)]")
    date_start = fields.Date(string='Start Date', readonly=True)
    wo_ok = fields.Boolean("Work order approved")

    def action_view_tasks_main(self):
        action = self.env['ir.actions.act_window'].with_context(
            {'active_id': self.id})._for_xml_id(
            'project.act_project_project_2_project_task_all')
        return action

    @api.model
    def create(self, vals_list):
        sequence = self.env['ir.sequence'].next_by_code(
            'project.crowe.sequence') or _('New')
        customer_name = self.env['res.partner'].browse(
            vals_list['partner_id']).name
        vals_list['name'] = sequence + customer_name
        res = super(ProjectInherit, self).create(vals_list)
        if res.sale_order_id:
            res.write({
                'user_id': res.sale_order_id.create_uid.id
            })
        return res

    @api.depends('task_ids.user_ids')
    def _compute_task_users(self):
        for rec in self:
            rec.write({
                'task_user_ids': [
                    fields.Command.set(rec.mapped('task_ids.user_ids.id'))]
            })
            ids = rec.mapped('task_ids.user_ids')
            for user in ids:
                followers = self.env['mail.followers'].search([
                    ('res_id', '=', rec.id),
                    ('res_model', '=', rec._name),
                    ('partner_id', '=', user.partner_id.id)
                ])
                if not followers:
                    followers = self.env['mail.followers'].create({
                        'res_id': rec.id,
                        'res_model': rec._name,
                        'partner_id': user.partner_id.id
                    })

    @api.depends('invoice_count')
    def _compute_total_invoiced(self):
        for rec in self:
            query = self.env['account.move.line']._search(
                [('move_id.move_type', 'in',
                  self.env['account.move'].get_sale_types())])
            query.order = None
            query.add_where('analytic_distribution ? %s',
                            [str(rec.analytic_account_id.id)])
            query_string, query_param = query.select(
                'DISTINCT account_move_line.move_id')
            self._cr.execute(query_string, query_param)
            move_ids = [line.get('move_id') for line in
                        self._cr.dictfetchall()]
            invoices = self.env['account.move'].browse(move_ids).sudo().mapped(
                'amount_total')
            rec.sudo().write({
                'total_invoiced': sum(invoices)
            })
