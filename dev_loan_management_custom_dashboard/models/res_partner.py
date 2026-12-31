from odoo import api,models, fields


class ResPartner(models.Model):
    _inherit = 'res.partner'

    @api.onchange('zip','country_id','street','city')
    def _onchange_zip(self):
        geo_obj = self.env['base.geocoder']
        street = self.street
        zip = self.zip
        city = self.city
        state = self.state_id.name
        country = self.country_id.name
        search = geo_obj.geo_query_address(street=street, zip=zip, city=city,
                                           state=state, country=country)
        result = geo_obj.geo_find(search, force_country=country)
        if result is None:
            search = geo_obj.geo_query_address(city=city, state=state, country=country)
            result = geo_obj.geo_find(search, force_country=country)
        if result:
            self.write({
                'partner_latitude': result[0],
                'partner_longitude': result[1],
                'date_localization': fields.Date.context_today(self)
            })

    def write(self, vals):
        for rec in self:
            if 'partner_longitude' not in vals and 'partner_latitude' not in vals:
                vals['partner_latitude'] = rec.partner_latitude
                vals['partner_longitude'] = rec.partner_longitude
            return super().write(vals)
