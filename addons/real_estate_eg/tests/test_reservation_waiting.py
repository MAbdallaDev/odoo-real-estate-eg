from odoo import fields
from odoo.exceptions import AccessError
from odoo.tests import tagged

from .common import RealEstateCommon


@tagged("post_install", "-at_install")
class TestReservationWaiting(RealEstateCommon):
    """US-14 (v1.1 fix): requests waiting on a unit (BR-49) close once the
    unit has a contract, and the contract's reservation link accepts an
    unchanged value. Horizon New Cairo's agent is agent A."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.project.write({"user_id": cls.agent_a.id, "reservation_amount": 100_000})

    def _request(self, partner, unit=None):
        return (
            self.env["real.estate.reservation"]
            .with_user(self.agent_a)
            .create({"partner_id": partner.id, "unit_id": (unit or self.unit_3br).id})
        )

    def _reserved(self, reservation):
        reservation.with_user(self.agent_a).action_agent_confirm()
        payment = self.init_payment(
            100_000, post=True, date=fields.Date.today(), partner=reservation.partner_id
        )
        reservation.with_user(self.accountant).payment_id = payment
        reservation.with_user(self.manager).action_reserve()
        return reservation

    def test_us_14_waiting_requests_stay_while_the_unit_is_held(self):
        """BR-49: while another request holds the unit, the others wait (if
        the hold ends, the agent can confirm one of them)."""
        winner = self._request(self.customer_foreign)
        waiting = self._request(self.customer_eg)
        winner.with_user(self.agent_a).action_agent_confirm()
        self.assertEqual(waiting.state, "requested")
        winner.with_user(self.agent_a).action_reject()
        waiting.with_user(self.agent_a).action_agent_confirm()
        self.assertEqual(waiting.state, "agent_confirmed")

    def test_ac_14_5_confirmed_contract_closes_waiting_requests(self):
        """BR-49: Create Contract makes a draft; the other requests keep
        waiting (the draft may still be cancelled). Once the contract is
        confirmed the unit is sold: they are rejected with a note and the
        agent's to-do is closed; requests on other units are not touched."""
        # Requests are made while the unit is available (BR-49).
        winner = self._request(self.customer_foreign)
        waiting = self._request(self.customer_eg)
        other_unit = self._request(self.customer_eg, unit=self.unit_2br)
        self._reserved(winner)
        action = winner.with_user(self.agent_a).action_create_contract()
        contract = self.env["real.estate.contract"].browse(action["res_id"])
        self.assertEqual(winner.state, "converted")
        self.assertEqual(waiting.state, "requested")
        self.assertTrue(waiting.activity_ids)
        self._confirmed(self.add_schedule(contract))
        self.assertEqual(waiting.state, "rejected")
        self.assertFalse(waiting.activity_ids)
        self.assertTrue(
            any(contract.name in (m.body or "") for m in waiting.message_ids)
        )
        self.assertEqual(other_unit.state, "requested")

    def test_ac_14_5_cancelled_draft_leaves_requests_waiting(self):
        """BR-49: a direct draft contract on a unit with waiting requests
        leaves them open; cancelled, the unit is available and one of them
        can be confirmed. A direct contract once confirmed closes them."""
        waiting = self._request(self.customer_foreign)
        draft = self.create_contract(partner=self.customer_eg)
        self.assertEqual(waiting.state, "requested")
        draft.with_user(self.agent_a).action_cancel()
        waiting.with_user(self.agent_a).action_agent_confirm()
        self.assertEqual(waiting.state, "agent_confirmed")

        on_2br = self._request(self.customer_foreign, unit=self.unit_2br)
        self._confirmed(self.add_schedule(self.create_contract(unit=self.unit_2br)))
        self.assertEqual(on_2br.state, "rejected")

    def test_ac_14_6_unchanged_reservation_link_may_be_written(self):
        """BR-54: writing the link a contract already has (e.g. an import
        file with the column) is accepted; changing it is not."""
        contract = self.create_contract(unit=self.unit_2br)
        contract.with_user(self.manager).write({"reservation_id": False})
        reservation = self._request(self.customer_foreign)
        with self.assertRaises(AccessError):
            contract.with_user(self.manager).reservation_id = reservation
