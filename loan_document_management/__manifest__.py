# -*- coding: utf-8 -*-
{
    "name": " Loan Document Management Module",
    "depends": ["base", 'mail', 'sign', 'attachment_indexation', 'portal', 'sms', 'dev_loan_management','sign_module_auto_fill_option'],
    "category": "",
    "version": "19.0.1.0.0",
    'author': 'The Lange Companies',
    "data": [
        'data/signature_item_data_type.xml',
        'views/dev_loan_loan_views.xml',
        'views/sign_template_views.xml',
    ],
    'assets': {
            'web.assets_backend': [
                'loan_document_management/static/src/components/sign_request/signable_PDF_iframe.js',
            ],
            'web.assets_frontend': [
                'loan_document_management/static/src/components/sign_request/signable_PDF_iframe.js',
            ],
            'sign.assets_public_sign': [
                'loan_document_management/static/src/components/sign_request/signable_PDF_iframe.js',
            ],
        },
    "license": "LGPL-3",
    "summary": "Lange Real Estate (RE) Residential and Commercial "
               "Document Management and signature approval",
    "application": False,
    "installable": True,
}
