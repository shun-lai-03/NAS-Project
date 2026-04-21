# models/approval_request.py
from odoo import api,models, fields, _
from odoo.exceptions import UserError

class ApprovalRequest(models.Model):
    _inherit = 'approval.request'

    request_status = fields.Selection([
        ('new', 'To Submit'),
        ('pending', 'Submitted'),
        ('checked', 'Checked'),
        # ('acknowledged', 'Acknowledged'),
        ('approved', 'Approved'),
        ('refused', 'Refused'),
    ], default="new", index=True, tracking=True,
        group_expand=True)
    is_pre_budget = fields.Boolean("Pre-Budget", default=False,)
    can_approve = fields.Boolean(
        string="Can Approve",
        compute="_compute_can_approve",
        store=False
    )
    purchase_ids = fields.One2many(
        'purchase.order',
        'approval_id',
        string="Purchase Orders"
    )

    purchase_count = fields.Integer(
        string="Purchase Count",
        compute="_compute_purchase_count"
    )
    is_requester = fields.Boolean(compute="_compute_is_requester")
    vendor_id = fields.Many2one('res.partner', "Vendor")

    @api.onchange('is_pre_budget')
    def _compute_pre_budget(self):
        for line in self.product_line_ids:
            if self.is_pre_budget:
                line.update({'is_pre_budget': True})
            else:
                line.update({'is_pre_budget': False})

    def _compute_is_requester(self):
        for rec in self:
            rec.is_requester = self.env.user == rec.request_owner_id


    def _compute_purchase_count(self):
        for rec in self:
            rec.purchase_count = len(rec.purchase_ids)

    # def action_create_purchase(self):
    #     for rec in self:
    #
    #         # check (important)
    #         if rec.request_status != 'approved':
    #             raise UserError("You can only create Purchase after final approval.")
    #
    #         if not rec.vendor_id:
    #             raise UserError("Please add Vendor Name!")
    #
    #         if rec.purchase_ids:
    #             raise UserError("Purchase Order already created.")
    #
    #         order_lines = []
    #
    #         for line in rec.product_line_ids:  # adjust field name
    #             order_lines.append((0, 0, {
    #                 'product_id': line.product_id.id,
    #                 'name': line.product_id.name,
    #                 'product_qty': line.quantity,
    #                 'price_unit': line.product_id.standard_price or 0.0,
    #                 'date_planned': fields.Datetime.now(),
    #             }))
    #
    #         po = self.env['purchase.order'].create({
    #             'partner_id': rec.vendor_id.id,  # make sure you have vendor
    #             'approval_id': rec.id,
    #             'order_line': order_lines,
    #         })
    #
    #         return {
    #             'type': 'ir.actions.act_window',
    #             'res_model': 'purchase.order',
    #             'res_id': po.id,
    #             'view_mode': 'form',
    #         }

    # def action_view_purchase(self):
    #     self.ensure_one()
    #
    #     action = self.env.ref('purchase.purchase_rfq').read()[0]
    #     action['domain'] = [('approval_id', '=', self.id)]
    #     return action

    @api.depends('amount', 'company_id', 'request_status', 'is_pre_budget')
    def _compute_can_approve(self):
        for rec in self:
            user = self.env.user
            amount = rec.amount or 0.0

            is_checker = user.has_group('nas_access_rights.group_hierarchy_procurement')
            # is_ack = user.has_group('nas_access_rights.group_hierarchy_acknowledge')
            is_hod = user.has_group('nas_access_rights.group_hierarchy_hod')
            is_coo = user.has_group('nas_access_rights.group_hierarchy_coo')
            is_cfo = user.has_group('nas_access_rights.group_hierarchy_cfo')
            is_ceo = user.has_group('nas_access_rights.group_hierarchy_ceo')

            # Default False
            rec.can_approve = False

            # Company restriction
            if rec.company_id not in user.company_ids:
                continue

            # Step 1: Checker
            if rec.request_status == 'pending' and is_checker:
                rec.can_approve = True

            # Step 2: Acknowledge
            # elif rec.request_status == 'checked' and is_ack:
            #     rec.can_approve = True

            # Step 3: Final Approval (Amount based)
            # elif rec.request_status == 'acknowledged':
            elif rec.request_status == 'checked':

                # ✅ CASE 1: PRE-BUDGET
                if rec.is_pre_budget:
                    if amount <= 3_000_000 and is_hod:
                        rec.can_approve = True

                    elif 3_000_000 < amount <= 5_000_000 and (is_coo or is_cfo):
                        rec.can_approve = True

                    elif amount > 5_000_000 and is_ceo:
                        rec.can_approve = True

                # ❌ CASE 2: NON PRE-BUDGET → CEO ONLY
                else:
                    if is_ceo:
                        rec.can_approve = True

    def action_approve(self):
        for rec in self:
            current_user = self.env.user
            amount = rec.amount or 0.0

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
                        raise UserError("Only COO or CFO of this company can approve requests between 3,000,000 and 5,000,000.")

                elif amount > 5_000_000:
                    if not is_ceo:
                        raise UserError("Only CEO can approve requests above 5,000,000.")
            else:
                if not is_ceo:
                    raise UserError("Only CEO can approve requests without budgets.")

            self.write({'request_status': 'approved'})

            # Get accounting users (all 3 groups)
            group_readonly = self.env.ref('account.group_account_readonly')
            group_user = self.env.ref('account.group_account_user')
            group_manager = self.env.ref('account.group_account_manager')

            users = (group_readonly.users | group_user.users | group_manager.users)
            partners = users.mapped('partner_id')
            message = ", ".join(self.mapped('category_id.name')) + " Approved"
            import pdb
            pdb.set_trace()
            # Send notification to bell icon
            rec.sudo().message_notify(
                partner_ids=partners.ids,
                body=message,
                subject="Approval Notification",
            )


    def action_submit_customize(self):
        for rec in self:

            if rec.request_owner_id.id != self.env.user.id:
                raise UserError("Only requester can submit.")
            rec.request_status = 'pending'

    def action_checker(self):
        for rec in self:
            if not self.env.user.has_group('nas_access_rights.group_hierarchy_procurement'):
                raise UserError("Only Checker can perform this action.")
            rec.request_status = 'checked'

    # def action_acknowledge(self):
    #     for rec in self:
    #         if not self.env.user.has_group('nas_access_rights.group_hierarchy_acknowledge'):
    #             raise UserError("Only HOD can acknowledge.")
    #         rec.request_status = 'acknowledged'



    def action_refuse_customize(self):
        for rec in self:
            current_user = self.env.user

            # =========================
            # ROLE DETECTION
            # =========================
            is_checker = current_user.has_group('nas_access_rights.group_hierarchy_procurement')
            # is_ack = current_user.has_group('nas_access_rights.group_hierarchy_acknowledge')
            is_hod = current_user.has_group('nas_access_rights.group_hierarchy_hod')
            is_coo = current_user.has_group('nas_access_rights.group_hierarchy_coo')
            is_cfo = current_user.has_group('nas_access_rights.group_hierarchy_cfo')
            is_ceo = current_user.has_group('nas_access_rights.group_hierarchy_ceo')

            # =========================
            # BASE RECIPIENT (Requester)
            # =========================
            recipients = []

            if rec.request_owner_id.partner_id.email:
                recipients.append(rec.request_owner_id.partner_id.email)

            # =========================
            # GET USERS BY ROLE
            # =========================
            def get_group_users(xml_id):
                users = self.env['res.users'].search([
                    ('groups_id', 'in', self.env.ref(xml_id).id)
                ])
                return users.mapped('partner_id.email')

            checker_emails = get_group_users('nas_access_rights.group_hierarchy_procurement')
            ack_emails = get_group_users('nas_access_rights.group_hierarchy_acknowledge')
            hod_emails = get_group_users('nas_access_rights.group_hierarchy_hod')
            coo_emails = get_group_users('nas_access_rights.group_hierarchy_coo')
            cfo_emails = get_group_users('nas_access_rights.group_hierarchy_cfo')

            # =========================
            # NOTIFICATION LOGIC
            # =========================
            if is_checker:
                # Only requester (already added)
                pass

            # elif is_ack:
            #     recipients += checker_emails

            elif is_hod:
                recipients += checker_emails + ack_emails

            elif is_coo or is_cfo:
                recipients += checker_emails + ack_emails + hod_emails

            elif is_ceo:
                recipients += checker_emails + ack_emails + hod_emails + coo_emails + cfo_emails

            # =========================
            # CLEAN EMAIL LIST
            # =========================
            recipients = list(set(filter(None, recipients)))

            # =========================
            # ROLE NAME
            # =========================
            role = "User"
            if is_checker:
                role = "Checker"
            # elif is_ack:
            #     role = "Acknowledge"
            elif is_hod:
                role = "HOD"
            elif is_coo:
                role = "COO"
            elif is_cfo:
                role = "CFO"
            elif is_ceo:
                role = "CEO"

            # SEND EMAIL
            if recipients:
                subject = _("Approval Request Refused")

                body = _(
                    "Your request <b>%s</b> has been refused by %s (%s)."
                ) % (rec.name, current_user.name, role)

                mail_values = {
                    'subject': subject,
                    'body_html': body,
                    'email_to': ','.join(recipients),
                }
                self.env['mail.mail'].create(mail_values).send()
            # import pdb
            # pdb.set_trace()
            self.request_status = 'refused'

class ApprovalRequestLine(models.Model):
    _inherit = 'approval.product.line'

    is_pre_budget = fields.Boolean(string="Pre-Budget")
