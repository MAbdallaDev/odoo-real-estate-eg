from odoo import api, fields, models


class RealEstateProject(models.Model):
    _name = "real.estate.project"
    _description = "Real Estate Project"
    _order = "code"

    # Translatable: customers read the project in their own language.
    name = fields.Char(required=True, translate=True)
    code = fields.Char(required=True, help="Short code used in unit codes, e.g. HNC.")
    location = fields.Char(translate=True)
    expected_delivery_date = fields.Date()
    active = fields.Boolean(default=True)
    # Odoo hygiene: every model carries its company and currency.
    company_id = fields.Many2one(
        "res.company", required=True, index=True, default=lambda self: self.env.company
    )
    currency_id = fields.Many2one(related="company_id.currency_id")
    # BR-51 (v1.1): the agent who handles this project's reservation requests;
    # empty sends them to the sales managers.
    user_id = fields.Many2one(
        "res.users", string="Sales Agent", domain=[("share", "=", False)]
    )
    # BR-52 (v1.1): the default reservation amount (جدية الحجز).
    reservation_amount = fields.Monetary()
    unit_ids = fields.One2many("real.estate.unit", "project_id", string="Units")
    unit_count = fields.Integer(compute="_compute_unit_count")

    _reservation_amount_not_negative = models.Constraint(
        "CHECK (reservation_amount >= 0)",
        "The reservation amount cannot be negative.",
    )

    # BR-01 style: codes are unique inside a company (units use the same rule).
    _code_company_unique = models.Constraint(
        "UNIQUE (company_id, code)",
        "A project code must be unique within its company.",
    )

    @api.depends("unit_ids")
    def _compute_unit_count(self):
        for project in self:
            project.unit_count = len(project.unit_ids)
