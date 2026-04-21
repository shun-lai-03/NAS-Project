from odoo import models, fields

class OutBudgetWizard(models.TransientModel):
    _name = 'approval.outbudget.wizard'

    request_id = fields.Many2one('approvals.request')

    def action_send_ceo(self):
        self.request_id.is_out_budget = True
        self.request_id.action_confirm()