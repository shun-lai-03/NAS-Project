{
    'name': "Inventory Management Customization",
    'summary': '''
        This module is an Odoo application that provides the inventory connected to accounting(add needed fields).
    ''',
    'author': 'SLT',
    'version': '18.0.1.0.0',
    'license': 'LGPL-3',
    'depends': ['base','purchase','contacts'],
    'data': [
        # 'security/ir.model.access.csv',
        'views/product_category_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
        ],
    },
    'images': ['static/description/inv_logo.png'],
    'application': True,
}
