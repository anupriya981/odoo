{
    'name': 'RGDS Automations',
    'version': '19.0.1.0.0',
    'depends': ['base', 'mail', 'stock', 'sale_management','twilio_sms_odoo', 'sms'],
    'summary': 'additional automations in RGDS',
    'description': 'additional automations in RGDS',
    'author': "The Lange Companies",
    'license': 'LGPL-3',
    'data': [
        'data/data_automation.xml',
        'data/automations_mail_template.xml',
        'data/rgds_scheduled_actions.xml',
        'data/old_dominion_carrier_data.xml',
        'data/saia_data_template.xml',
        'data/ready_to_delivery_template.xml',
        'views/sale_order_views.xml',
        'views/stock_picking_views.xml',
    ]
}
