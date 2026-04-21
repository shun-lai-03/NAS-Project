from odoo import api, fields, models, _
from odoo.exceptions import UserError


class SalesOrderExt(models.Model):
    _inherit = 'sale.order'

    sales_type = fields.Selection([('pre_sale',"Pre-Sale"),('credit_sale',"Credit Sale"),('cash_sale',"Cash Sale")],
                                  string='Sales Type', default='', required=True)

    @api.model
    def action_confirm(self):
        # Call the original action_confirm first
        res = super(SalesOrderExt, self).action_confirm()

        # After confirming, propagate sales_type to all related pickings
        for order in self:
            for picking in order.picking_ids:
                # 1️⃣ Stock Picking
                picking.sales_type = order.sales_type

                # 2️⃣ Stock Moves
                for move in picking.move_ids:
                    move.sales_type = order.sales_type

                # 3️⃣ Stock Move Lines
                for move_line in picking.move_line_ids:
                    move_line.sales_type = order.sales_type

        return res


    def _prepare_invoice(self):
        invoice_vals = super(SalesOrderExt, self)._prepare_invoice()

        # 1️⃣ Set sales_type on invoice
        invoice_vals['sales_type'] = self.sales_type
        return invoice_vals