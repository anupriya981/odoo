# -*- coding: utf-8 -*-
{
    'name': 'OWL Advanced Training',
    'version': '1.0',
    'summary': 'Interactive training module for Advanced OWL concepts',
    'sequence': 10,
    'description': """
        A training module covering advanced OWL 2 concepts:
        - useSubEnv
        - useExternalListener
        - props & t-component
        - slots & t-set-slot
        - bus_service communication
        - real-time bus channels
        - synthetic events
    """,
    'category': 'Hidden/Tools',
    'depends': ['base', 'web', 'bus'],
    'data': [
        'views/menu.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'owl_advanced_training/static/src/scss/style.scss',
            'owl_advanced_training/static/src/components/main/main.js',
            'owl_advanced_training/static/src/components/main/main.xml',
            'owl_advanced_training/static/src/components/sub_env/sub_env.js',
            'owl_advanced_training/static/src/components/sub_env/sub_env.xml',
            'owl_advanced_training/static/src/components/external_listener/external_listener.js',
            'owl_advanced_training/static/src/components/external_listener/external_listener.xml',
            'owl_advanced_training/static/src/components/props_demo/props_demo.js',
            'owl_advanced_training/static/src/components/props_demo/props_demo.xml',
            'owl_advanced_training/static/src/components/slots_demo/slots_demo.js',
            'owl_advanced_training/static/src/components/slots_demo/slots_demo.xml',
            'owl_advanced_training/static/src/components/bus_service_demo/bus_service_demo.js',
            'owl_advanced_training/static/src/components/bus_service_demo/bus_service_demo.xml',
            'owl_advanced_training/static/src/components/realtime_bus/realtime_bus.js',
            'owl_advanced_training/static/src/components/realtime_bus/realtime_bus.xml',
            'owl_advanced_training/static/src/components/synthetic_events/synthetic_events.js',
            'owl_advanced_training/static/src/components/synthetic_events/synthetic_events.xml',
        ],
    },
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
