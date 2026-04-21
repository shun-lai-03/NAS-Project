from odoo import models, fields

class StockPicking(models.Model):
    _inherit = 'stock.picking'

    sales_type = fields.Selection([
        ('pre_sale', "Pre-Sale"),
        ('credit_sale', "Credit Sale"),
        ('cash_sale', "Cash Sale")
    ], string="Sales Type")


class StockMove(models.Model):
    _inherit = 'stock.move'

    sales_type = fields.Selection([
        ('pre_sale', "Pre-Sale"),
        ('credit_sale', "Credit Sale"),
        ('cash_sale', "Cash Sale")
    ], string="Sales Type")


class StockMoveLine(models.Model):
    _inherit = 'stock.move.line'

    sales_type = fields.Selection([
        ('pre_sale', "Pre-Sale"),
        ('credit_sale', "Credit Sale"),
        ('cash_sale', "Cash Sale")
    ], string="Sales Type")