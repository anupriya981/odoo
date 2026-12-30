from odoo import models, api, _
from datetime import datetime, timedelta
from odoo.exceptions import ValidationError


class AccountAnalyticLine(models.Model):
    _inherit = 'account.analytic.line'

    @api.constrains('date')
    def _check_date(self):
        current_date = datetime.now().date()
        eight_days_ago = current_date - timedelta(days=8)
        for rec in self:
            if rec.project_id:
                if rec.date < eight_days_ago:
                    raise ValidationError(_('Time sheet Entry is out of the '
                                            'period'))

    def write(self, vals):
        for record in self:
            # Calculate the date 15 days ago
            limit_date = datetime.now().date() - timedelta(days=15)
            # Check if the timesheet record is older than the limit date
            if record.date < limit_date:
                raise ValidationError(_("Cannot edit timesheet records older "
                                        "than 15 days."))
            return super(AccountAnalyticLine, self).write(vals)


