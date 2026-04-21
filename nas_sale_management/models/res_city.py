from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

class ResCity(models.Model):
    _name = "res.city.customize"
    _description = "City"

    name = fields.Char(required=True)
    state_id = fields.Many2one("res.country.state")

    # _sql_constraints = [
    #     ('city_unique', 'unique(name)', 'City already exists!')
    # ]

    @api.constrains('name')
    def _check_unique_city_insensitive(self):
        for record in self:
            # Search for any city with the same name (case-insensitive)
            # excluding the current record itself
            duplicate = self.search([
                ('id', '!=', record.id),
                ('name', '=ilike', record.name)
            ], limit=1)
            if duplicate:
                raise ValidationError(_("City name '%s' already exists (case-insensitive)!") % record.name)