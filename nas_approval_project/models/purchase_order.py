from odoo import api,models, fields, _
from odoo.exceptions import UserError

class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    approval_id = fields.Many2one(
        'approval.request',  # replace with your model
        string="Approval Reference"
    )