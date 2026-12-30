# -*- coding: utf-8 -*-
{
    "name": "My Custom Widget",
    "version": "19.0.1.0.0",
    "depends": ["web","base"],
    "data": [
        "views/res_partner_views.xml",
        "views/my_widget_views.xml",
        ],
    "assets":
        {
            "web.assets_backend": [
                "my_widget_module/static/src/js/my_text_field.js",
                "my_widget_module/static/src/xml/my_text_field.xml",
                "my_widget_module/static/src/css/my_text_field.css",
                "my_widget_module/static/src/js/my_widget.js",
                "my_widget_module/static/src/xml/my_widget.xml",
            ],
    },
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}


