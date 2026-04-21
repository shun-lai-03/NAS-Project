{
    'name': "Purchase Order Customization",
    'summary': '''
        This module is an Odoo application that provides the purchase order connected to accounting(add needed fields).
    ''',
    'author': 'SLT',
    'version': '18.0.1.0.0',
    'license': 'LGPL-3',
    'depends': ['base','purchase','contacts','nas_access_rights'],
    'data': [
        # 'security/ir.model.access.csv',
        'views/purchase_order_view.xml',

    ],
    'assets': {
        'web.assets_backend': [
        ],
    },
    'images': ['static/description/logo.png'],
    'application': True,
}
