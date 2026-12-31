from odoo import api, fields, models
import logging

_logger = logging.getLogger(__name__)


class DeliveryAddressBatch(models.Model):
    _name = 'delivery.address.batch'
    _description = 'Delivery Address Batch'

    name = fields.Char(string='Batch Name')
    data = fields.Json(string='Data', help='Content of Data')
    state = fields.Selection([
        ('draft', 'Draft'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ], default='draft', string="Status")

    @api.model
    def action_create_delivery_batch(self, batch_size=500):
        """
        Create batches for partners missing latitude or longitude
        """

        partners = self.env['res.partner'].search([
            '|',
            ('partner_latitude', '=', False),
            ('partner_longitude', '=', False),
        ])

        if not partners:
            return False

        total_partners = len(partners)
        batch_number = 1
        created_batches = []

        for i in range(0, total_partners, batch_size):
            chunk = partners[i:i + batch_size]

            batch_data = []
            for partner in chunk:
                batch_data.append({
                    'id': partner.id,
                    'name': partner.name,
                    'street': partner.street,
                    'city': partner.city,
                    'zip': partner.zip,
                    'country': partner.country_id.name if partner.country_id else '',
                    'latitude': partner.partner_latitude,
                    'longitude': partner.partner_longitude,
                })

            batch = self.create({
                'name': f'Geo Batch {batch_number}',
                'data': batch_data,
                'state': 'draft',
            })

            created_batches.append(batch.id)
            batch_number += 1

        return created_batches

    @api.model
    def action_fetch_geo_location(self):
        """
        Process one draft batch at a time
        Call geo_localize() for each partner
        """

        # Take only ONE draft batch
        batch = self.search([('state', '=', 'draft')], limit=1)

        if not batch:
            _logger.info("No draft batches found.")
            return False

        batch.state = 'processing'

        try:
            partner_ids = [rec.get('id') for rec in (batch.data or [])]

            partners = self.env['res.partner'].browse(partner_ids)

            for partner in partners:
                try:
                    # Skip if already geolocated
                    if partner.partner_latitude and partner.partner_longitude:
                        continue

                    partner.geo_localize()

                except Exception as e:
                    _logger.error(
                        "Geo location failed for partner %s: %s",
                        partner.id, str(e)
                    )

            batch.state = 'completed'

        except Exception as e:
            batch.state = 'failed'
            _logger.error("Batch processing failed: %s", str(e))

        return True

    def action_reset_to_draft(self):
        self.write({
            'state': 'draft'
        })
