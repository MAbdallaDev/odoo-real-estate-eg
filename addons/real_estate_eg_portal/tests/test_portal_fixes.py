from odoo.exceptions import AccessError
from odoo.tests import HttpCase, new_test_user, tagged

AGENT = "real_estate_eg.group_real_estate_agent"


@tagged("post_install", "-at_install")
class TestPortalFixes(HttpCase):
    """US-15 (v1.1 fixes from the integration review): a customer's closed
    request on a unit now held for someone else still lists; empty dates
    are null; collections figures are for staff only (BR-56, BR-58).

    Customers A and B both asked for unit 0101; the agent confirmed B's
    request and rejected A's. Customer A has a contract on unit 0201."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.agent = new_test_user(cls.env, login="re_fix_agent", groups=AGENT)
        cls.customer_a = new_test_user(
            cls.env, login="re_fix_customer_a", groups="base.group_portal"
        )
        cls.customer_b = new_test_user(
            cls.env, login="re_fix_customer_b", groups="base.group_portal"
        )
        cls.key_a = (
            cls.env["res.users.apikeys"]
            .with_user(cls.customer_a)
            .sudo()
            ._generate(None, "test", None)
        )
        project = cls.env["real.estate.project"].create(
            {"name": "Fix Gardens", "code": "FXG", "user_id": cls.agent.id}
        )
        cls.unit, cls.unit_sold = cls.env["real.estate.unit"].create(
            [
                {
                    "code": code,
                    "project_id": project.id,
                    "unit_type": "apartment",
                    "bedrooms": 2,
                    "area": 120,
                    "list_price": 5_000_000,
                }
                for code in ("FXG-0101", "FXG-0201")
            ]
        )
        Reservation = cls.env["real.estate.reservation"]
        cls.request_a = Reservation.create(
            {"partner_id": cls.customer_a.partner_id.id, "unit_id": cls.unit.id}
        )
        cls.request_b = Reservation.create(
            {"partner_id": cls.customer_b.partner_id.id, "unit_id": cls.unit.id}
        )
        cls.request_b.with_user(cls.agent).action_agent_confirm()
        cls.request_a.with_user(cls.agent).action_reject()
        cls.contract_a = cls.env["real.estate.contract"].create(
            {
                "partner_id": cls.customer_a.partner_id.id,
                "unit_id": cls.unit_sold.id,
                "user_id": cls.agent.id,
                "date": "2026-01-10",
            }
        )

    def _call(self, path):
        self.env.flush_all()
        response = self.url_open(
            "/api/v1/" + path, headers={"Authorization": f"Bearer {self.key_a}"}
        )
        self.env.invalidate_all()
        return response

    def test_us_15_closed_request_on_a_unit_held_for_another(self):
        """The list and the detail answer, naming the unit; the unit itself
        stays hidden from A (BR-50)."""
        response = self._call("reservations")
        self.assertEqual(response.status_code, 200, response.text)
        rows = response.json()["data"]
        self.assertEqual([row["id"] for row in rows], [self.request_a.id])
        self.assertEqual(rows[0]["state"], "rejected")
        self.assertEqual(rows[0]["unit"], {"id": self.unit.id, "name": "FXG-0101"})
        detail = self._call(f"reservations/{self.request_a.id}")
        self.assertEqual(detail.status_code, 200, detail.text)
        self.assertEqual(self._call(f"units/{self.unit.id}").status_code, 404)

    def test_ac_15_4_empty_hold_date_is_null(self):
        """BR-58: a date the reservation does not have is null, not false."""
        row = self._call(f"reservations/{self.request_a.id}").json()
        self.assertIsNone(row["hold_until"])
        self.assertIsNone(row["contract_id"])

    def test_ac_15_4_collections_figures_are_internal(self):
        """BR-56: by RPC too, a customer reads their schedule's amounts and
        states, not the collections and cancellation figures; staff still
        do; the API still answers."""
        lines = self.env["real.estate.installment"].search(
            [("contract_id", "=", self.contract_a.id)]
        )
        contract = self.contract_a.with_user(self.customer_a)
        portal_lines = self.env["real.estate.installment"].with_user(self.customer_a)
        for field in (
            "days_past_due",
            "aging_bucket",
            "late_fee_accrued",
            "late_fee_billed",
            "late_fee_unbilled",
            "late_fee_final",
        ):
            with self.subTest(field=field), self.assertRaises(AccessError):
                portal_lines.search_read(
                    [("contract_id", "=", self.contract_a.id)], [field]
                )
        for field in ("cancel_reason", "retention_amount", "refundable_amount"):
            with self.subTest(field=field), self.assertRaises(AccessError):
                contract.read([field])
        # What the customer may read is unchanged.
        contract.read(["price", "state", "amount_paid", "amount_outstanding"])
        portal_lines.search_read(
            [("contract_id", "=", self.contract_a.id)],
            ["amount", "date_due", "state", "is_overdue", "amount_residual"],
        )
        # Staff see everything, as before.
        self.contract_a.with_user(self.agent).read(
            ["cancel_reason", "late_fee_accrued"]
        )
        lines.with_user(self.agent).read(["days_past_due", "aging_bucket"])
        response = self._call(f"installments?contract_id={self.contract_a.id}")
        self.assertEqual(response.status_code, 200, response.text)
