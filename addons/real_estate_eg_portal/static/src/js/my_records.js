import {Component, onWillStart, useState} from "@odoo/owl";
import {_t} from "@web/core/l10n/translation";
import {registry} from "@web/core/registry";
import {useService} from "@web/core/utils/hooks";
import {
  Pager,
  contractState,
  formatDate,
  formatMoney,
  initials,
  installmentState,
  paidPercent,
  reservationState,
} from "./common";
import {
  StepBar,
  WorkflowSteps,
  contractSteps,
  dayCount,
  daysLeft,
  reservationSteps,
} from "./workflow";

/**
 * US-16 / US-19: the customer's own records, read through the API as the
 * customer (BR-56): reservations, contracts and one contract's schedule
 * (AC-16.2).
 */

class ApiList extends Component {
  static props = {};
  /** The API path of the list and its page size. */
  path = "";
  limit = 20;

  setup() {
    this.api = useService("real_estate_eg_portal.api");
    this.formatMoney = formatMoney;
    this.formatDate = formatDate;
    this.paidPercent = paidPercent;
    this.state = useState({
      page: 1,
      records: [],
      meta: {page: 1, limit: this.limit, total: 0},
      loading: true,
      error: "",
      ...this.initialState(),
    });
    onWillStart(() => this.load());
  }

  initialState() {
    return {};
  }

  params() {
    return {};
  }

  async load() {
    const state = this.state;
    state.loading = true;
    state.error = "";
    try {
      const result = await this.api.get(this.path, {
        ...this.params(),
        page: state.page,
        limit: this.limit,
      });
      state.records = result.data;
      state.meta = result.meta;
    } catch (error) {
      state.error = error.message;
    } finally {
      state.loading = false;
    }
  }

  onPage(page) {
    this.state.page = page;
    this.load();
  }
}

/** The states of a reservation that is still going (BR-48). */
const OPEN_RESERVATION_STATES = ["requested", "agent_confirmed", "reserved"];

/** AC-16.2: my reservations and where each one stands. */
export class ReservationList extends ApiList {
  static template = "real_estate_eg_portal.ReservationList";
  static components = {Pager, StepBar};
  path = "reservations";
  reservationState = reservationState;

  /** US-19: the requests still going, first. */
  get openRecords() {
    return this.state.records.filter((r) => OPEN_RESERVATION_STATES.includes(r.state));
  }

  /** US-19: converted, rejected and expired ones, after the open ones. */
  get closedRecords() {
    return this.state.records.filter((r) => !OPEN_RESERVATION_STATES.includes(r.state));
  }

  /** BR-64: the steps of the card (the list has no step dates). */
  stepsOf(reservation) {
    return reservationSteps(reservation);
  }
}

/** How many schedule lines show before "Show all". */
const SCHEDULE_PREVIEW = 8;

/** AC-16.2: my contracts, with what is paid and what is left. */
export class ContractList extends ApiList {
  /** The maintenance deposit still to pay, shown once under the cards. */
  get maintenanceNote() {
    const withDeposit = this.state.records.filter((c) => c.maintenance_left > 0);
    if (!withDeposit.length) {
      return "";
    }
    return withDeposit
      .map((c) => formatMoney(c.maintenance_left, c.currency))
      .join(", ");
  }

  static template = "real_estate_eg_portal.ContractList";
  static components = {Pager};
  path = "contracts";
  contractState = contractState;
}

/** AC-16.2 / US-19: one contract and its installment schedule. */
export class ContractDetail extends ApiList {
  static template = "real_estate_eg_portal.ContractDetail";
  static components = {Pager, WorkflowSteps};
  static props = {contractId: Number};
  path = "installments";
  limit = 100;
  contractState = contractState;
  installmentState = installmentState;

  initialState() {
    return {contract: null, tab: "topay", showAll: false};
  }

  params() {
    return {contract_id: this.props.contractId};
  }

  async load() {
    if (!this.state.contract) {
      try {
        this.state.contract = await this.api.get(`contracts/${this.props.contractId}`);
      } catch (error) {
        this.state.error = error.message;
        this.state.loading = false;
        return;
      }
    }
    return super.load();
  }

  /** BR-64: the contract's workflow, for the tracker. */
  get steps() {
    return contractSteps(this.state.contract);
  }

  /** US-19: the filter tabs, each with how many lines it holds. An overdue
   * line is still to pay: it stays in "To pay", marked red. */
  get tabs() {
    return [
      {key: "topay", label: _t("To pay")},
      {key: "paid", label: _t("Paid")},
      {key: "all", label: _t("All")},
    ].map((tab) => ({
      ...tab,
      count: this.linesOf(tab.key).length,
    }));
  }

  linesOf(tab) {
    const records = this.state.records;
    if (tab === "paid") {
      return records.filter((line) => line.state === "paid");
    }
    if (tab === "topay") {
      return records.filter((line) => !["paid", "cancelled"].includes(line.state));
    }
    return records;
  }

  /** The lines of the loaded page that the tab shows (paid or still open). */
  get tabRecords() {
    return this.linesOf(this.state.tab);
  }

  /** The first lines only, until the customer asks for all of them. */
  get visibleRecords() {
    const lines = this.tabRecords;
    return this.state.showAll ? lines : lines.slice(0, SCHEDULE_PREVIEW);
  }

  /** The "next payment" line, with the days left until it is due. */
  get nextDue() {
    const next = this.state.contract && this.state.contract.next_installment;
    if (!next || !next.date_due) {
      return "";
    }
    const days = daysLeft(next.date_due);
    return days > 0 ? _t("in %s", dayCount(days)) : _t("today");
  }

  /** The line the "Next payment" box talks about. */
  isNext(line) {
    const next = this.state.contract && this.state.contract.next_installment;
    return Boolean(next && !line.is_overdue && next.label === line.label);
  }

  setTab(tab) {
    this.state.tab = tab;
    this.state.showAll = false;
  }
}

/**
 * US-18 / BR-65: one reservation: where it stands, what comes next, the unit
 * and the details sent with the request.
 */
export class ReservationDetail extends Component {
  static template = "real_estate_eg_portal.ReservationDetail";
  static components = {WorkflowSteps};
  static props = {reservationId: Number, unitTypes: Array};

  setup() {
    this.api = useService("real_estate_eg_portal.api");
    this.formatDate = formatDate;
    this.formatMoney = formatMoney;
    this.reservationState = reservationState;
    this.dayCount = dayCount;
    this.initials = initials;
    this.state = useState({reservation: null, loading: true, error: ""});
    onWillStart(async () => {
      try {
        this.state.reservation = await this.api.get(
          `reservations/${this.props.reservationId}`
        );
      } catch (error) {
        this.state.error = error.message;
      } finally {
        this.state.loading = false;
      }
    });
  }

  get steps() {
    return reservationSteps(this.state.reservation);
  }

  get daysLeft() {
    return daysLeft(this.state.reservation.hold_until);
  }

  /** US-19: the day the hold began: the agent's confirmation. */
  get holdStart() {
    const steps = this.state.reservation.steps || {};
    return steps.agent_confirmed || steps.requested;
  }

  /** US-19: how much of the hold has passed, for the bar (null: unknown). */
  get holdPercent() {
    const {hold_until: end} = this.state.reservation;
    if (!end || !this.holdStart) {
      return null;
    }
    const day = (value) => new Date(`${String(value).slice(0, 10)}T00:00:00`);
    const total = day(end) - day(this.holdStart);
    const left = daysLeft(end) * 86400000;
    return total > 0
      ? Math.min(100, Math.max(0, Math.round((100 * (total - left)) / total)))
      : 100;
  }

  unitTypeLabel(value) {
    const type = this.props.unitTypes.find((t) => t.value === value);
    return type ? type.label : value;
  }
}

const components = registry.category("public_components");
components.add("real_estate_eg_portal.ReservationDetail", ReservationDetail);
components.add("real_estate_eg_portal.ReservationList", ReservationList);
components.add("real_estate_eg_portal.ContractList", ContractList);
components.add("real_estate_eg_portal.ContractDetail", ContractDetail);
