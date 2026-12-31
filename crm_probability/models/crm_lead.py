from odoo import models, fields, api

class CrmLead(models.Model):
    _inherit = 'crm.lead'
    _order = 'date_deadline asc'

    probability_selection = fields.Selection([
        ('20', '20%'),
        ('40', '40%'),
        ('60', '60%'),
        ('80', '80%'),
        ('90', '90%'),
        ('95', '95%'),
    ], string='Probability Selection')

    probability_selection_rgds = fields.Selection([
        ('5', '5%'),
        ('30', '30%'),
        ('40', '40%'),
        ('50', '50%'),
        ('75', '75%'),
        ('100', '100%'),
    ], string='Probability Selection RGDS')

    budgetary_status = fields.Selection([
        ('budgetary', 'Budgetary'),
        ('revised', 'Revised'),
        ('vetting', 'Vetting'),
    ], string='WIP Status')

    STAGE_RGDS_MAP = {
        'qualified': '5',
        'rfq': '30',
        'close in 30 days': '75',
        'close in 60 days': '50',
        'close in 120 days': '30',
        'won': '100',
        'lost': '0',
    }

    def _is_rgds_company(self):
        """
        Check if the current user's company is RedGuard Diversified Structures
        or any of its branch/child companies.
        """
        rgds_parent_name = 'RedGuard Diversified Structures'
        company = self.company_id

        if company.name.strip().lower() == rgds_parent_name.strip().lower():
            return True

        parent = company.parent_id
        while parent:
            if parent.name.strip().lower() == rgds_parent_name.strip().lower():
                return True
            parent = parent.parent_id

        return False

    def write(self, vals):
        """
        Override write() to handle stage changes from ALL views
        (kanban drag-drop, list view, form view, etc.).
        Skips 'won' and 'lost' as they are handled by their own action overrides.
        """
        result = super().write(vals)

        if 'stage_id' in vals:
            for rec in self:
                if not rec._is_rgds_company():
                    continue

                stage_name = rec.stage_id.name.strip().lower() if rec.stage_id else ''

                # Won and Lost are handled by their own action overrides
                if stage_name in ('lost', 'won'):
                    continue

                rgds_prob = self.STAGE_RGDS_MAP.get(stage_name, False)

                if rgds_prob:
                    rec.write({
                        'probability_selection_rgds': rgds_prob,
                        'probability': int(rgds_prob),
                    })
                else:
                    rec.write({'probability_selection_rgds': False})

        return result

    def action_set_won_rainbowman(self):
        """
        Override using super() to set probability_selection_rgds to 100%
        when Won button is clicked, only for RGDS and its branches.
        """
        self.ensure_one()

        if self._is_rgds_company():
            self.write({
                'probability_selection_rgds': '100',
                'probability': 100,
            })

        return super().action_set_won_rainbowman()

    def action_set_lost(self, **kwargs):
        """
        Override using super() to clear probability_selection_rgds and set
        probability to 0 when Mark as Lost is triggered,
        only for RGDS and its branches.
        """
        result = super().action_set_lost(**kwargs)

        for rec in self:
            if rec._is_rgds_company():
                rec.write({
                    'probability_selection_rgds': False,
                    'probability': 0,
                })

        return result

    @api.onchange('probability_selection')
    def _onchange_probability_selection(self):
        if self.probability_selection:
            self.probability = int(self.probability_selection)

    @api.onchange('probability')
    def _onchange_probability(self):
        for rec in self:
            if rec.probability is not None:
                prob = rec.probability
                ranges = [20, 40, 60, 80, 90, 95]
                for r in ranges:
                    if prob <= r:
                        rec.probability_selection = str(r)
                        break
            else:
                rec.probability_selection = False

    @api.onchange('stage_id')
    def _onchange_stage_id_rgds(self):
        """
        Kept for immediate UI feedback in form view before saving.
        Skips won/lost as they are handled by action overrides.
        """
        for rec in self:
            if not self._is_rgds_company():
                return

            if rec.stage_id and rec.stage_id.name:
                stage_name = rec.stage_id.name.strip().lower()

                # Won and Lost are handled by their own action overrides
                if stage_name in ('lost', 'won'):
                    return

                rec.probability_selection_rgds = self.STAGE_RGDS_MAP.get(stage_name, False)
            else:
                rec.probability_selection_rgds = False

    @api.onchange('probability_selection_rgds')
    def _onchange_probability_selection_rgds(self):
        """
        Sync probability field when RGDS selection is changed manually.
        Only applies to RedGuard Diversified Structures and its branches.
        """
        if not self._is_rgds_company():
            return

        if self.probability_selection_rgds:
            self.probability = int(self.probability_selection_rgds)