{
    'name': 'Stock Internal Transfer Draft Lot',
    'version': '1.0',
    'category': 'Inventory/Inventory',
    'summary': 'Allow choosing serial numbers in draft stage for internal transfers',
    'description': 'Modifies the stock workflow to allow choosing serial numbers during the draft stage in internal transfers.',
    'depends': ['stock'],
    'data': [
        'views/stock_picking_views.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
