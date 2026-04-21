from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class AccountMove(models.Model):
    _inherit = 'res.partner'

    customer_type = fields.Selection([('external', "External"), ('internal', "Internal")], string="Customer Type", default="")
    city_id = fields.Many2one("res.city.customize", string="City", domain="[('state_id','=',state_id)]")
    city = fields.Char(string="City", readonly=True,compute="_get_city_id",store=True)
    customer_code = fields.Char(
        string="Customer Code",
        copy=False,
        index=True
    )

    @api.constrains('customer_code')
    def _check_unique_customer_code_insensitive(self):
        for record in self:
            duplicate = self.search([
                ('id', '!=', record.id),
                ('name', '=ilike', record.customer_code)
            ], limit=1)
            if duplicate:
                raise ValidationError(_("Customer Code '%s' already exists (case-insensitive)!") % record.customer_code)

    @api.depends('city_id')
    def _get_city_id(self):
        if self.city_id:
            self.city = self.city_id.name
