from odoo import api,fields,models,tools

class ProductCategory(models.Model):
    _inherit = 'product.category'

    x_company_id = fields.Many2one(
        'res.company',
        string="Company"
    )

# Extend Product Template
class ProductTemplate(models.Model):
    _inherit = 'product.template'

    categ_id = fields.Many2one(
        'product.category',
        string="Product Category",
        domain="""
        ['|',
            ('x_company_id', '=', False),
            ('x_company_id', '=', context.get('allowed_company_ids')[0])
        ]
        """
    )