from odoo.tests import new_test_user, tagged

from odoo.addons.real_estate_eg.tests.common import RealEstateCommon

from ..controllers.main import PortalApi


@tagged("post_install", "-at_install")
class TestInstallmentStatus(RealEstateCommon):
    """AC-16.2 (walk-through fix, 2026-12-02): a schedule line that is not
    invoiced yet is still to pay. Its `amount_residual` comes from its
    invoice, so it was 0 and the portal showed it as Paid, with nothing left.

    Example A confirmed on 10 Jan 2027; installment 1 invoiced on 10 Apr 2027
    and paid in full; installment 2 not invoiced yet. Read as the customer's
    portal user, with real invoices and payments (v1 helpers)."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.portal_user = new_test_user(
            cls.env,
            login="re_status_customer",
            groups="base.group_portal",
            partner_id=cls.customer_eg.id,
            company_id=cls.env.company.id,
            company_ids=[(6, 0, cls.env.company.ids)],
        )

    def test_ac_16_2_line_not_invoiced_is_still_to_pay(self):
        contract, line_1 = self._installment_1_invoiced()
        self._pay(line_1, line_1.amount, "2027-04-15")
        line_2 = contract.installment_ids.filtered(lambda x: x.number == 2)
        self.assertEqual(line_1.state, "paid")
        self.assertEqual(line_2.state, "scheduled")
        self.assertEqual(line_2.amount_residual, 0)  # no invoice yet

        api = PortalApi()
        as_customer = contract.with_user(self.portal_user)
        paid = api._installment(line_1.with_user(self.portal_user))
        self.assertEqual(paid["state"], "paid")
        self.assertEqual(paid["amount_residual"], 0)
        to_pay = api._installment(line_2.with_user(self.portal_user))
        self.assertEqual(to_pay["state"], "scheduled")
        self.assertEqual(to_pay["amount_residual"], line_2.amount)

        # The contract: what is left is every line still open, invoiced or
        # not; "outstanding" stays the invoiced part only (staff meaning).
        data = api._contract(as_customer)
        lines = contract.installment_ids
        self.assertEqual(
            data["amount_left"],
            sum(lines.mapped("amount")) - contract.amount_paid,
        )
        self.assertEqual(data["amount_outstanding"], contract.amount_outstanding)
        self.assertGreater(data["amount_left"], data["amount_outstanding"])
