from odoo import api, fields, models

from ..demo import real_estate_portal_demo

# BR-64 (US-18): the date each step of a reservation's workflow was reached,
# for the customer's tracker. The request date is the record's create_date.
RESERVATION_STEP_FIELDS = {
    "agent_confirmed": "confirmed_on",
    "reserved": "reserved_on",
    "converted": "closed_on",
    "rejected": "closed_on",
    "expired": "closed_on",
}
# BR-64: the contract's draft, confirmation and delivery dates exist already
# (create_date, confirmation_date, delivery_date); only its end is stamped.
CONTRACT_END_STATES = ("closed", "cancelled")


def _post_needs_write_for_customers(records, message_operation):
    """BR-56: customers only read their reservations and contracts. Odoo lets
    anyone who can read these records post on their chatter (their
    ``_mail_post_access`` is "read", for staff); for a user who is not an
    employee, posting needs write access, which customers do not have.
    Staff keep the real_estate_eg rule."""
    if message_operation == "create" and not records.env.user._is_internal():
        return dict.fromkeys(records, "write")
    return None


class RealEstateReservation(models.Model):
    """BR-57: the identity a customer types with a portal request. Kept on the
    request, not written to the contact: the agent checks it against the card
    when they call the customer and copies it to the contact (BR-05, BR-06),
    so the portal never edits contacts and never says whether a number is
    already known."""

    _inherit = "real.estate.reservation"

    customer_nationality = fields.Selection(
        [("egyptian", "Egyptian"), ("foreign", "Foreign")],
        string="Nationality (portal)",
        readonly=True,
        copy=False,
    )
    customer_national_id = fields.Char(
        string="National ID (portal)", readonly=True, copy=False
    )
    customer_passport_number = fields.Char(
        string="Passport Number (portal)", readonly=True, copy=False
    )
    # BR-56: the notes of the agent's call are for staff, not for the customer
    # (employees are all in base.group_user, so staff see no change).
    note = fields.Text(groups="base.group_user")

    # BR-64 (US-18): when the reservation was confirmed by the agent,
    # reserved by the manager, and closed (converted, rejected or expired).
    # Stamped by the system when the state changes; reservations older than
    # this version have none, and the tracker shows the step without a date.
    confirmed_on = fields.Datetime(
        string="Agent Confirmed On", readonly=True, copy=False
    )
    reserved_on = fields.Datetime(readonly=True, copy=False)
    closed_on = fields.Datetime(readonly=True, copy=False)

    def write(self, vals):
        field = RESERVATION_STEP_FIELDS.get(vals.get("state"))
        # Only the records whose state really changes get the date.
        moving = self.filtered(lambda r: r.state != vals["state"]) if field else None
        res = super().write(vals)
        if moving:
            # As superuser: these are system fields, and a state change is
            # already written as superuser by the reservation's buttons.
            moving.sudo().write({field: fields.Datetime.now()})
        return res

    def _mail_get_operation_for_mail_message_operation(self, message_operation):
        return _post_needs_write_for_customers(
            self, message_operation
        ) or super()._mail_get_operation_for_mail_message_operation(message_operation)

    @api.model
    def _demo_load_portal(self):
        """The portal's demo (demo/real_estate_portal_demo.xml calls it, only
        when the module is installed with demo data)."""
        real_estate_portal_demo.load(self.env)


class RealEstateContract(models.Model):
    _inherit = "real.estate.contract"

    # BR-56: the collections flag (BR-31) is internal.
    at_risk = fields.Boolean(groups="base.group_user")
    # BR-56 (v1.1 fix): collections and cancellation figures are internal too.
    late_fee_accrued = fields.Monetary(groups="base.group_user")
    late_fee_unbilled = fields.Monetary(groups="base.group_user")
    cancel_reason = fields.Text(groups="base.group_user")
    retention_amount = fields.Monetary(groups="base.group_user")
    refundable_amount = fields.Monetary(groups="base.group_user")

    # BR-64 (US-18): when the contract was closed or cancelled; its draft,
    # confirmation and delivery dates exist already.
    closed_on = fields.Date(readonly=True, copy=False)

    def write(self, vals):
        ending = (
            self.filtered(lambda c: c.state != vals["state"])
            if vals.get("state") in CONTRACT_END_STATES
            else None
        )
        res = super().write(vals)
        if ending:
            ending.sudo().write({"closed_on": fields.Date.context_today(self)})
        return res

    def _mail_get_operation_for_mail_message_operation(self, message_operation):
        return _post_needs_write_for_customers(
            self, message_operation
        ) or super()._mail_get_operation_for_mail_message_operation(message_operation)


class RealEstateInstallment(models.Model):
    """BR-56 (v1.1 fix): the collections figures of a schedule line are for
    staff; customers read the amounts, the due date, the state and whether
    the line is overdue."""

    _inherit = "real.estate.installment"

    days_past_due = fields.Integer(groups="base.group_user")
    aging_bucket = fields.Selection(groups="base.group_user")
    late_fee_accrued = fields.Float(groups="base.group_user")
    late_fee_billed = fields.Float(groups="base.group_user")
    late_fee_unbilled = fields.Float(groups="base.group_user")
    late_fee_display = fields.Monetary(groups="base.group_user")
    late_fee_final = fields.Boolean(groups="base.group_user")
