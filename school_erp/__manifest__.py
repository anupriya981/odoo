# -*- coding: utf-8 -*-
{
    'name': "School ERP",
    'version': '19.0.1.1.0',
    'depends': ['base'],
    'summary': """ School Management""",
    'author': "Aiswarya",
    'description': """Efficient school education management""",
    'category': 'Education',
    'website': 'www.mywebsite.com',
    'license': "LGPL-3",
    'sequence': 1,
    'data': [
        "security/ir.model.access.csv",
        "views/school_student_views.xml",
        "views/school_class_views.xml",
    ],
    'application': True,
    'installable': True
}

