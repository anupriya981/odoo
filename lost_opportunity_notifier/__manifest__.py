{
    'name': 'Lost Opportunity Notifier',
    'version': '19.0.1.0.0',
    'summary': 'Sends an email when an opportunity is marked as lost.',
    'description': 'This module sends an email notification to a specified user when a CRM opportunity is moved to the "Lost" stage for specific branches.',
    'author': "The Lange Companies",
    'depends': ['crm', 'base_automation'],
    'data': [
        'data/lost_opportunity_email_template.xml',
        'data/automated_actions.xml',
    ],
    'installable': True,
    'application': False,
}
