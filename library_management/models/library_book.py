from odoo import _, fields, models


class LibraryBook(models.Model):
    _name = 'library.book'
    _description = 'Library Book'

    name = fields.Char(string='Title', required=True)
    author = fields.Char(string='Author')
    published_date = fields.Date(string='Published On')
    state = fields.Selection([
        ('draft', 'Draft'),
        ('available', 'Available'),
        ('borrowed', 'Borrowed'),
    ], default='draft', string='Status')

    def action_view_author_books(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Books by %s', self.author),
            'res_model': 'library.book',
            'view_mode': 'list,form',
            'domain': [('author', '=', self.author)],
            'context': {'default_author': self.author},
            'target': 'current',
        }
