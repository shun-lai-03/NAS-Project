{
    'name': "Approval Customization",
    'summary': '''
        The 'Approval' module is an Odoo application that provides the step by step approvals, the related approvers.
    ''',
    'author': 'SLT',
    'version': '18.0.1.0.0',
    'license': 'LGPL-3',
    'depends': ['approvals', 'contacts', 'purchase', 'hr_expense', 'nas_access_rights'],
    'data': [
        # 'security/ir.model.access.csv',
        # 'wizard/out_budget_wizard_views.xml',
        'views/approval_views.xml',
        'views/purchase_order_view.xml',
    ],
    'assets': {
        'web.assets_backend': [
        ],
    },
    'images': ['static/description/approved_logo.png'],
    'application': True,
}
