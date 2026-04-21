from odoo import models, fields, api
from datetime import datetime,date

class AccountMove(models.Model):
    _inherit = 'account.move'

    # Ensure this field exists on the invoice to trigger logic
    sales_type = fields.Selection([
        ('pre_sale', 'Pre-Sale'),
        ('credit_sale', 'Credit Sale'),
        ('cash_sale', 'Cash Sale')
    ], string="Sales Type")

    def _get_last_invoice_number(self, year, month):
        domain = [
            ("move_type", "in", ("out_invoice", "out_refund")),
            ("name", "like", f"INV/{year}/{month}/%"),
        ]
        last = self.search(domain, order="name desc", limit=1)
        return last.name if last else False

    def _generate_monthly_invoice_number(self):
        today = self.invoice_date or datetime.today().date()

        year = today.strftime("%Y")
        month = today.strftime("%m")

        last = self._get_last_invoice_number(year, month)
        if last:
            number = int(last.split("/")[-1]) + 1
        else:
            number = 1

        return f"INV/{year}/{month}/{str(number).zfill(5)}"

    def action_post(self):
        for move in self:

            if move.move_type == "out_invoice":
                move.name = move._generate_monthly_invoice_number()
                # import pdb; pdb.set_trace()
        return super().action_post()

# class AccountMoveLine(models.Model):
#     _inherit = 'account.move.line'
#
#     # Ensure this field exists on the invoice to trigger logic
#     sales_type = fields.Selection([
#         ('pre_sale', 'Pre-Sale'),
#         ('credit_sale', 'Credit Sale'),
#         ('cash_sale', 'Cash Sale')
#     ], string="Sales Type")