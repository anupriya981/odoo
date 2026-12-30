{
    'name': 'OWL Widget Test',
    'version': '1.0',
    'summary': 'Test Module for OWL Widgets',
    'sequence': 10,
    'description': """Testing MultiRecordSelector, RecordSelector, RecordAutocomplete, TagsList, Notebook, Pager.""",
    'category': 'Hidden',
    'depends': ['base', 'web'],
    'data': [
        'views/menu.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'owl_widget_test/static/src/js/widget_test_dashboard.js',
            'owl_widget_test/static/src/xml/widget_test_dashboard.xml',
        ],
    },
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
