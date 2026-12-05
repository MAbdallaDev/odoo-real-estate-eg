from odoo import fields
from odoo.tests import HttpCase, new_test_user, tagged

AGENT = "real_estate_eg.group_real_estate_agent"
# BR-06: a valid Egyptian national ID (born 15 January 1999).
NATIONAL_ID = "29901158800017"


@tagged("post_install", "-at_install")
class TestWorkflowPages(HttpCase):
    """US-18 (v1.1): where a customer's reservation and contract stand.
    BR-64, BR-65.

    Customer A asked for unit 0101 (Egyptian, with a national ID) and for
    unit 0102, which the agent then confirmed for customer B. A has a draft
    contract on unit 0103 with its schedule. The agent is Mona Adel."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.agent = new_test_user(
            cls.env, login="re_wf_agent", name="Mona Adel", groups=AGENT
        )
        cls.customer_a = new_test_user(
            cls.env, login="re_wf_customer_a", groups="base.group_portal"
        )
        cls.customer_b = new_test_user(
            cls.env, login="re_wf_customer_b", groups="base.group_portal"
        )
        cls.key_a = (
            cls.env["res.users.apikeys"]
            .with_user(cls.customer_a)
            .sudo()
            ._generate(None, "test", None)
        )
        project = cls.env["real.estate.project"].create(
            {
                "name": "Workflow Heights",
                "code": "WFH",
                "user_id": cls.agent.id,
                "reservation_amount": 100_000,
            }
        )
        cls.unit, cls.unit_taken, cls.unit_contract = cls.env[
            "real.estate.unit"
        ].create(
            [
                {
                    "code": code,
                    "project_id": project.id,
                    "unit_type": "apartment",
                    "bedrooms": 2,
                    "area": 120,
                    "list_price": 6_000_000,
                }
                for code in ("WFH-0101", "WFH-0102", "WFH-0103")
            ]
        )
        Reservation = cls.env["real.estate.reservation"]
        cls.request_a = Reservation.create(
            {
                "partner_id": cls.customer_a.partner_id.id,
                "unit_id": cls.unit.id,
                "note": "Agent's call notes",
                "customer_nationality": "egyptian",
                "customer_national_id": NATIONAL_ID,
            }
        )
        cls.request_a_taken = Reservation.create(
            {"partner_id": cls.customer_a.partner_id.id, "unit_id": cls.unit_taken.id}
        )
        held_b = Reservation.create(
            {"partner_id": cls.customer_b.partner_id.id, "unit_id": cls.unit_taken.id}
        )
        held_b.with_user(cls.agent).action_agent_confirm()
        cls.request_a_taken.with_user(cls.agent).action_reject()
        plan = cls.env["real.estate.plan.template"].create(
            {
                "name": "Standard 8 years",
                "code": "WF-STD-8Q",
                "down_payment_percent": 10,
                "installment_count": 32,
                "frequency": "quarterly",
                "first_installment_months": 3,
                "maintenance_percent": 8,
                "maintenance_due": "delivery",
            }
        )
        cls.contract = cls.env["real.estate.contract"].create(
            {
                "partner_id": cls.customer_a.partner_id.id,
                "unit_id": cls.unit_contract.id,
                "user_id": cls.agent.id,
                "date": "2026-01-10",
            }
        )
        cls.contract._generate_schedule(plan)

    def _get(self, path):
        self.env.flush_all()
        response = self.url_open(
            "/api/v1/" + path, headers={"Authorization": f"Bearer {self.key_a}"}
        )
        self.env.invalidate_all()
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    # ------------------------------------------------------------------
    # BR-65: a reservation's details
    # ------------------------------------------------------------------

    def test_us_18_reservation_details(self):
        """The workflow dates, the agent, the identity masked, the unit; never
        the agent's note (BR-56)."""
        data = self._get(f"reservations/{self.request_a.id}")
        self.assertEqual(data["state"], "requested")
        steps = data["steps"]
        self.assertTrue(steps["requested"])
        self.assertIsNone(steps["agent_confirmed"])
        self.assertIsNone(steps["reserved"])
        self.assertIsNone(steps["closed"])
        self.assertEqual(data["agent"], "Mona Adel")
        self.assertEqual(data["nationality"], "egyptian")
        self.assertEqual(data["identity"], "29901•••••••17")
        self.assertNotIn(NATIONAL_ID, str(data))
        self.assertEqual(data["unit_details"]["code"], "WFH-0101")
        self.assertNotIn("note", data)
        self.assertNotIn("call notes", str(data))

    def test_ac_18_steps_are_stamped(self):
        """BR-64: each state change stamps its date: confirmed, reserved,
        closed."""
        self.request_a.with_user(self.agent).action_agent_confirm()
        self.assertTrue(self.request_a.confirmed_on)
        self.assertFalse(self.request_a.reserved_on)
        # Reserved needs a paid amount (BR-52); the stamp is what is tested.
        self.request_a.sudo().write({"state": "reserved"})
        self.assertTrue(self.request_a.reserved_on)
        self.request_a.sudo().write({"state": "rejected"})
        self.assertEqual(self.request_a.state, "rejected")
        self.assertTrue(self.request_a.closed_on)
        steps = self._get(f"reservations/{self.request_a.id}")["steps"]
        self.assertTrue(all(steps.values()), steps)
        # Writing the same state again does not move the date.
        closed_on = self.request_a.closed_on
        self.request_a.sudo().write({"state": "rejected"})
        self.assertEqual(self.request_a.closed_on, closed_on)

    def test_ac_18_closed_request_on_a_unit_taken_by_another(self):
        """The rejected request still lists its unit's code, but not the
        unit's details: it is held for customer B (BR-50)."""
        data = self._get(f"reservations/{self.request_a_taken.id}")
        self.assertEqual(data["state"], "rejected")
        self.assertEqual(data["unit"]["name"], "WFH-0102")
        self.assertIsNone(data["unit_details"])
        self.assertTrue(data["steps"]["closed"])

    def test_ac_18_mask(self):
        """BR-64: at least half of a number, and four characters, are hidden;
        a short number is hidden whole."""
        from ..controllers.main import PortalApi

        self.assertEqual(PortalApi._mask(NATIONAL_ID), "29901•••••••17")
        self.assertEqual(PortalApi._mask("X1234567"), "X1••••67")
        self.assertEqual(PortalApi._mask("A12345678"), "A1•••••78")
        self.assertEqual(PortalApi._mask("AB1234"), "••••••")
        self.assertEqual(PortalApi._mask("A123"), "••••")
        self.assertIsNone(PortalApi._mask(False))

    # ------------------------------------------------------------------
    # BR-65: a contract's details
    # ------------------------------------------------------------------

    def test_us_18_contract_details(self):
        """The workflow dates, the next line to pay and the overdue total;
        cancelling stamps the end."""
        data = self._get(f"contracts/{self.contract.id}")
        self.assertEqual(data["state"], "draft")
        self.assertTrue(data["steps"]["draft"])
        self.assertIsNone(data["steps"]["confirmed"])
        self.assertEqual(data["overdue_amount"], 0)
        # BR-15: the down payment, due on the contract date, comes first.
        self.assertEqual(data["next_installment"]["date_due"], "2026-01-10")
        self.assertEqual(
            data["project"]["location"], self.contract.project_id.location or None
        )
        self.assertEqual(data["next_installment"]["amount"], 600_000)
        self.assertEqual(
            data["next_installment"]["installments_count"],
            self.env["real.estate.installment"].search_count(
                [("contract_id", "=", self.contract.id)]
            ),
        )
        # US-19: how far the schedule has gone.
        schedule = self.contract.installment_ids
        deposits = schedule.filtered(lambda line: line.line_type == "maintenance")
        self.assertEqual(data["lines_total"], len(schedule))
        self.assertEqual(data["lines_paid"], 0)
        self.assertEqual(data["open_installments"], len(schedule - deposits))
        self.assertEqual(data["has_open_deposit"], bool(deposits))
        self.assertEqual(
            data["last_due_date"], str(max(d for d in schedule.mapped("date_due") if d))
        )

        # Confirmed (written directly: the invoicing of a real confirmation
        # is not what is tested here).
        self.contract.sudo().write(
            {"state": "confirmed", "confirmation_date": "2026-01-12"}
        )
        data = self._get(f"contracts/{self.contract.id}")
        self.assertEqual(data["steps"]["confirmed"], "2026-01-12")
        self.contract.sudo().write({"state": "cancelled"})
        today = fields.Date.context_today(self.contract)
        self.assertEqual(self.contract.closed_on, today)
        data = self._get(f"contracts/{self.contract.id}")
        self.assertEqual(data["steps"]["closed"], str(today))
        self.assertIsNone(data["next_installment"])

    # ------------------------------------------------------------------
    # BR-65: the page
    # ------------------------------------------------------------------

    def test_ac_18_reservation_page(self):
        """The page mounts its component for the customer; another
        customer's reservation is not found; staff go back to /my."""
        self.authenticate(self.customer_a.login, self.customer_a.login)
        response = self.url_open(f"/my/real-estate/reservations/{self.request_a.id}")
        self.assertEqual(response.status_code, 200, response.text)
        self.assertIn(
            '<owl-component name="real_estate_eg_portal.ReservationDetail"',
            response.text,
        )
        self.assertIn(self.request_a.name, response.text)
        other = self.env["real.estate.reservation"].search(
            [("partner_id", "=", self.customer_b.partner_id.id)]
        )
        response = self.url_open(f"/my/real-estate/reservations/{other.id}")
        self.assertEqual(response.status_code, 404)

        self.authenticate(self.agent.login, self.agent.login)
        response = self.url_open(
            f"/my/real-estate/reservations/{self.request_a.id}", allow_redirects=False
        )
        self.assertIn(response.status_code, (302, 303))
