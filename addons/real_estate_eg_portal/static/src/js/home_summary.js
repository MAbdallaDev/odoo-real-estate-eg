import {Component, onWillStart, useState} from "@odoo/owl";
import {registry} from "@web/core/registry";
import {useService} from "@web/core/utils/hooks";
import {
  contractState,
  formatDate,
  formatMoney,
  paidPercent,
  reservationState,
} from "./common";
import {dayCount, daysLeft} from "./workflow";

/**
 * US-19: the summary on top of the portal home (/my): the next payment, the
 * customer's unit and their open requests. It reads the contracts and
 * reservations endpoints as the customer (BR-56); if they fail, the summary
 * simply stays hidden and the cards of /my work as before.
 */
export class HomeSummary extends Component {
  static template = "real_estate_eg_portal.HomeSummary";
  static props = {};

  setup() {
    this.api = useService("real_estate_eg_portal.api");
    this.formatMoney = formatMoney;
    this.formatDate = formatDate;
    this.dayCount = dayCount;
    this.contractState = contractState;
    this.reservationState = reservationState;
    this.paidPercent = paidPercent;
    this.state = useState({
      loading: true,
      contract: null,
      next: null,
      nextDays: 0,
      open: [],
    });
    onWillStart(() => this.load());
  }

  async load() {
    const state = this.state;
    try {
      const [contracts, reservations] = await Promise.all([
        this.api.get("contracts", {limit: 20}),
        this.api.get("reservations", {limit: 50}),
      ]);
      const live = contracts.data.filter((c) =>
        ["confirmed", "delivered"].includes(c.state)
      );
      state.contract = live[0] || contracts.data[0] || null;
      // The earliest next installment over all live contracts.
      const next = live
        .filter((c) => c.next_installment)
        .map((c) => ({
          ...c.next_installment,
          reference: c.reference,
          contract_id: c.id,
          currency: c.currency,
        }))
        .sort((a, b) => String(a.date_due).localeCompare(String(b.date_due)))[0];
      state.next = next || null;
      state.nextDays = next ? daysLeft(next.date_due) : 0;
      state.open = reservations.data.filter((r) =>
        ["requested", "agent_confirmed", "reserved"].includes(r.state)
      );
    } catch {
      state.contract = null;
      state.next = null;
      state.open = [];
    } finally {
      state.loading = false;
    }
  }
}

registry
  .category("public_components")
  .add("real_estate_eg_portal.HomeSummary", HomeSummary);
