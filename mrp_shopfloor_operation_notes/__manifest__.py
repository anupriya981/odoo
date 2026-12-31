{
    'name': 'MRP Shop Floor Operation Notes',
    'version': '19.0.1.0.0',
    'summary': 'Tag Shop Floor Log Notes with operation, work center and employee, and mirror them to the MO.',
    'category': 'Manufacturing',
    'depends': ['mrp', 'mrp_workorder'],
    'data': [],
    'assets': {
        'web.assets_backend': [
            # 'mrp_shopfloor_operation_notes/static/src/**/*.js',
        ],
    },
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}