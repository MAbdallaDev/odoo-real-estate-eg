import {Component, onWillStart, useState} from "@odoo/owl";
import {registry} from "@web/core/registry";
import {_t} from "@web/core/l10n/translation";
import {useService} from "@web/core/utils/hooks";
import {
  contractState,
  formatDate,
  formatMoney,
  paidPercent,
  reservationState,
} from "./common";
import {dayCount, daysLeft} from "./workflow";

/** The badge of an open request on /my: what the customer waits for or has to
 * do (the design's wording), not the bare state name. */
function requestState(state) {
  const plain = reservationState(state);
  const wording = {
    requested: _t("Waiting for agent"),
    agent_confirmed: _t("Pay to reserve"),
  };
  // The design: grey while the customer waits, amber when they have to pay.
  const badge = state === "agent_confirmed" ? "text-bg-warning" : plain.badge;
  return {...plain, badge, label: wording[state] || plain.label};
}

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
    this.requestState = requestState;
    this.paidPercent = paidPercent;
    this.state = useState({
      loading: true,
      contract: null,
      next: null,
      nextDays: 0,
      open: [],
      projects: [],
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
    try {
      state.projects = (await this.api.get("projects", {limit: 6})).data;
    } catch {
      // The projects are an extra: the rest of the home works without them.
      state.projects = [];
    }
  }

  get totalUnits() {
    return this.state.projects.reduce((sum, p) => sum + p.available_units, 0);
  }
}

registry
  .category("public_components")
  .add("real_estate_eg_portal.HomeSummary", HomeSummary);
