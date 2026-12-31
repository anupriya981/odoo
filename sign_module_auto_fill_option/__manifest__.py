# -*- coding: utf-8 -*-
{
    'name': 'Sign module -Auto Fill Fields from any model',
    "depends": ["base", 'mail', 'attachment_indexation', 'portal', 'sms','sign', 'crm'],
    "category": "",
    "version": "19.0.1.0.0",
    'author': 'The Lange Companies',
    "data": [
        'views/sign_item_type.xml',
        'views/sign_template.xml',
        'views/sign_item_types_input_info_inherit.xml',
        'wizard/sign_send_request.xml',
    ],
     'assets': {
        'web.assets_backend': [
            'sign_module_auto_fill_option/static/src/scss/sign_template.scss',
            'sign_module_auto_fill_option/static/src/components/sign_request/signable_PDF_iframe.js',
            'sign_module_auto_fill_option/static/src/components/sign_template/sign_template_control_panel.js',
            'sign_module_auto_fill_option/static/src/components/sign_template/sign_template_control_panel.xml',
            'sign_module_auto_fill_option/static/src/components/sign_request/sign_items.xml'
        ],
        'web.assets_frontend': [
            'sign_module_auto_fill_option/static/src/components/sign_request/signable_PDF_iframe.js',
        ],
        'sign.assets_public_sign': [
            'sign_module_auto_fill_option/static/src/components/sign_request/signable_PDF_iframe.js',
        ],
    },
    "license": "LGPL-3",
    "summary": " ",
    "application": False,
    "installable": True,
    "auto_install": True,
}
