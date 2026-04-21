from odoo import fields,models,api, _
from odoo.exceptions import UserError


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    po_type = fields.Selection([('procurement', "Procurement"),], string='PO Type')
    is_pre_budget = fields.Boolean("Is Pre-Budget")
    can_approve = fields.Boolean(compute="_compute_can_approve", store=False)
    approval_stage = fields.Selection([
        ('draft', 'Draft'),
        ('checker', 'Checker'),
        ('approver', 'Waiting Approval'),
        ('approved', 'Approved'),
        ('purchase', 'Purchase Order'),
        ('done', 'Locked'),
        ('cancel', 'Cancelled'),

    ], default='draft', tracking=True)

    # state = fields.Selection([
    #     ('draft', 'RFQ'),
    #     ('sent', 'RFQ Sent'),
    #     ('to approve', 'To Approve'),
    #     ('checked', 'Checked'),
    #     ('purchase', 'Purchase Order'),
    #     ('done', 'Locked'),
    #     ('cancel', 'Cancelled')
    # ], string='Status', readonly=True, index=True, copy=False, default='draft', tracking=True)

    def button_cancel(self):
        res = super(PurchaseOrder, self).button_cancel()
        self.approval_stage = 'cancel'
        return res

    def button_draft(self):
        res = super(PurchaseOrder, self).button_draft()
        self.approval_stage = 'draft'
        return res

    @api.onchange('is_pre_budget')
    def _compute_pre_budget(self):
        for line in self.order_line:
            if self.is_pre_budget:
                line.update({'is_pre_budget': True})
            else:
                line.update({'is_pre_budget': False})

    def action_submit_customize(self):
        for rec in self:
            rec.approval_stage = 'checker'

    def action_checker_approve(self):
        for rec in self:
            if not self.env.user.has_group('nas_access_rights.group_hierarchy_procurement'):
                raise UserError("Only Checker can perform this action.")
            rec.approval_stage = 'approver'

    @api.depends('amount_total', 'company_id', 'approval_stage', 'is_pre_budget')
    def _compute_can_approve(self):
        for rec in self:
            user = self.env.user
            amount = rec.amount_total or 0.0

            is_checker = user.has_group('nas_access_rights.group_hierarchy_procurement')
            is_hod = user.has_group('nas_access_rights.group_hierarchy_hod')
            is_coo = user.has_group('nas_access_rights.group_hierarchy_coo')
            is_cfo = user.has_group('nas_access_rights.group_hierarchy_cfo')
            is_ceo = user.has_group('nas_access_rights.group_hierarchy_ceo')

            # Default False
            rec.can_approve = False

            # Company restriction
            if rec.company_id not in user.company_ids:
                continue

            if rec.approval_stage == 'checker' and is_checker:
                rec.can_approve = True

            elif rec.approval_stage == 'approver':

                if rec.is_pre_budget:
                    if amount <= 3_000_000 and is_hod:
                        rec.can_approve = True

                    elif 3_000_000 < amount <= 5_000_000 and (is_coo or is_cfo):
                        rec.can_approve = True

                    elif amount > 5_000_000 and is_ceo:
                        rec.can_approve = True

                else:
                    if is_ceo:
                        rec.can_approve = True

    def action_approve_custom(self):
        for rec in self:
            current_user = self.env.user
            amount = rec.amount_total or 0.0

            if rec.company_id not in current_user.company_ids:
                raise UserError("You are not allowed to approve this company's request.")

            is_hod = current_user.has_group('nas_access_rights.group_hierarchy_hod')
            is_coo = current_user.has_group('nas_access_rights.group_hierarchy_coo')
            is_cfo = current_user.has_group('nas_access_rights.group_hierarchy_cfo')
            is_ceo = current_user.has_group('nas_access_rights.group_hierarchy_ceo')

            if rec.is_pre_budget:
                if amount <= 3_000_000:
                    if not is_hod:
                        raise UserError("Only HOD of this company can approve requests up to 3,000,000.")

                elif amount < 3_000_000 <= 5_000_000:
                    if not is_coo or is_cfo:
                        raise UserError(
                            "Only COO or CFO of this company can approve requests between 3,000,000 and 5,000,000.")

                elif amount > 5_000_000:
                    if not is_ceo:
                        raise UserError("Only CEO can approve requests above 5,000,000.")
            else:
                if not is_ceo:
                    raise UserError("Only CEO can approve requests above 5,000,000.")

            rec.approval_stage = 'approved'

    def button_confirm(self):
        res = super(PurchaseOrder, self).button_confirm()
        self.approval_stage = 'purchase'
        return res

class PurchaseOrderLine(models.Model):
    _inherit = 'purchase.order.line'

    is_pre_budget = fields.Boolean(string="Is Pre-Budget")