{
    'name': 'Dev Loan Management Custom Dashboard',
    'version': '18.0.1.0.0',
    'description': """ Customer Lookup dashboard for dev loan management """,
    'license': 'LGPL-3',
    'author': "The Lange Companies",
    'depends': ['base', 'dev_loan_management', 'web_gantt'],
    'data': [
        'views/customer_lookup_dashboard_action.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'dev_loan_management_custom_dashboard/static/src/js/customer_lookup_dashboard.js',
            'dev_loan_management_custom_dashboard/static/src/xml/customer_lookup_dashboard.xml',
            'dev_loan_management_custom_dashboard/static/src/css/customer_lookup_dashboard.css',
            'dev_loan_management_custom_dashboard/static/src/js/customer_lookup.js',
            'dev_loan_management_custom_dashboard/static/src/xml/customer_lookup.xml',
            'dev_loan_management_custom_dashboard/static/src/css/customer_lookup.css',
            'dev_loan_management_custom_dashboard/static/src/js/customer_aging_report.js',
            'dev_loan_management_custom_dashboard/static/src/xml/customer_aging_report.xml',
            'dev_loan_management_custom_dashboard/static/src/css/customer_lookup_dashboard.css',
            'dev_loan_management_custom_dashboard/static/src/js/lease_timeline.js',
            'dev_loan_management_custom_dashboard/static/src/xml/leasing_time_line.xml',
            'dev_loan_management_custom_dashboard/static/src/js/market_penetration.js',
            'dev_loan_management_custom_dashboard/static/src/xml/market_penetration.xml',
            'dev_loan_management_custom_dashboard/static/src/js/monthly_review.js',
            'dev_loan_management_custom_dashboard/static/src/xml/monthly_review.xml',
            'https://fastly.jsdelivr.net/npm/echarts@5.5.1/dist/echarts.min.js',
        ],
    },

}
