{
    'name': 'Task Manager',
    'version': '19.0.1.0.0',
    'depends': ['web','base'],
    'data': [
        'views/menu.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'component_composition/static/src/components/counter.js',
            'component_composition/static/src/components/counter.xml',
            'component_composition/static/src/components/dashboard.js',
            'component_composition/static/src/components/dashboard.xml',
        ],
    },
}