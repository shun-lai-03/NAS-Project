{
    'name': "Sales Customization",
    'summary': '''
        This module is an Odoo application that provides the sales order connected to accounting(add needed fields).
    ''',
    'author': 'SLT',
    'version': '18.0.1.0.0',
    'license': 'LGPL-3',
    'depends': ['base','sale','contacts'],
    'data': [
        'security/ir.model.access.csv',
        'view/sales_order_ext_views.xml',
        'view/account_move_ext_views.xml',
        'view/res_partner_views.xml',
        'view/res_city_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
        ],
    },
    'images': ['static/description/logo.png'],
    'application': True,
}
