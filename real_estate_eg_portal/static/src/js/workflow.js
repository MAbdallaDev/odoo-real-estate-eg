import {Component} from "@odoo/owl";
import {_t} from "@web/core/l10n/translation";
import {formatDate, formatMonth} from "./common";

/**
 * US-18 / BR-64: a record's workflow as a row of steps. Each step is
 * {key, label, date, status}: "done" (reached), "now" (where the record
 * stands: it pulses), "stop" (rejected, expired or cancelled: red) or
 * "todo" (not reached yet).
 */
export class WorkflowSteps extends Component {
  static template = "real_estate_eg_portal.WorkflowSteps";
  static props = {steps: Array};

  setup() {
    this.formatDate = formatDate;
  }
}

/**
 * Builds the steps of a workflow. `order` is [[key, label], ...]; `current`
 * is the index of the step the record stands on, or the number of steps when
 * the workflow is complete; `stop` is {label, date} when it ended early:
 * the steps reached, then the red stop, and nothing after it.
 */
function buildSteps(order, dates, current, stop = null, notes = {}) {
  // An entry may carry the labels of its states: [key, label, {now, done}].
  const stateLabel = (label, labels, status) => (labels || {})[status] || label;
  const steps = order.map(([key, label, labels], index) => {
    const status = index < current ? "done" : index === current ? "now" : "todo";
    return {
      key,
      label: stateLabel(label, labels, status),
      date: index <= current ? dates[key] || null : null,
      note: notes[key] || null,
      status,
    };
  });
  if (stop) {
    const reached = order.slice(0, current + 1).map(([, label, labels], index) => ({
      ...steps[index],
      label: stateLabel(label, labels, "done"),
      status: "done",
    }));
    return [
      ...reached,
      {key: "stop", label: stop.label, date: stop.date, status: "stop"},
    ];
  }
  return steps;
}

/**
 * BR-48: Requested → Agent call → Pay & reserve → Contract. The agent call
 * is where a request stands until the agent confirms ("Agent confirmed"
 * once done), the payment where a held unit stands, the contract where a
 * reservation stands once paid.
 */
export function reservationSteps(reservation) {
  const dates = reservation.steps || {};
  const order = [
    ["requested", _t("Requested")],
    ["agent_confirmed", _t("Agent call"), {done: _t("Agent confirmed")}],
    ["reserved", _t("Pay & reserve")],
    ["converted", _t("Contract")],
  ];
  const position = {requested: 1, agent_confirmed: 2, reserved: 3, converted: 4};
  const state = reservation.state;
  if (state in position) {
    // Under the step a held unit stands on: how long the hold lasts. Under
    // the contract, while it is not reached: when it comes.
    const notes = {};
    if (state === "agent_confirmed" && reservation.hold_until) {
      notes.reserved = _t("now · %s left", dayCount(daysLeft(reservation.hold_until)));
    }
    if (position[state] < 3) {
      notes.converted = _t("after payment");
    }
    return buildSteps(
      order,
      {...dates, converted: dates.closed},
      position[state],
      null,
      notes
    );
  }
  // Rejected or expired: after the last step it reached. Only a held
  // reservation expires (BR-53), so an expired one was at least confirmed,
  // also when it is older than its step dates.
  let reached = dates.reserved ? 2 : dates.agent_confirmed ? 1 : 0;
  if (state === "expired") {
    reached = Math.max(reached, 1);
  }
  const label = state === "expired" ? _t("Expired") : _t("Rejected");
  return buildSteps(order, dates, reached, {label, date: dates.closed});
}

/** BR-09: Draft → Confirmed → Delivered → Closed. */
export function contractSteps(contract) {
  const dates = contract.steps || {};
  const order = [
    ["draft", _t("Draft")],
    ["confirmed", _t("Confirmed"), {now: _t("Confirmed · paying")}],
    ["delivered", _t("Delivered")],
    ["closed", _t("Fully paid")],
  ];
  const position = {draft: 0, confirmed: 1, delivered: 2, closed: 4};
  if (contract.state in position) {
    // Under a step: how far the schedule has gone, what the next steps are.
    const at = position[contract.state];
    const notes = {};
    if (at === 1 && contract.lines_total) {
      notes.confirmed = _t(
        "%s of %s lines paid",
        contract.lines_paid,
        contract.lines_total
      );
    }
    if (at < 2) {
      notes.delivered = _t("key handover");
    }
    if (at < 4 && contract.last_due_date) {
      notes.closed = _t("last line %s", formatMonth(contract.last_due_date));
    }
    return buildSteps(order, dates, at, null, notes);
  }
  // Cancelled: a delivered contract cannot be cancelled (BR-32), so it
  // went no further than confirmed, even if a delivery date was typed.
  const reached = dates.confirmed ? 1 : 0;
  return buildSteps(order, dates, reached, {
    label: _t("Cancelled"),
    date: dates.closed,
  });
}

/**
 * Calendar days from today to a date ("2026-12-01"), never below 0. A hold
 * expires the day after its date (BR-53), so 0 means "last day".
 */
export function daysLeft(date) {
  if (!date) {
    return null;
  }
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  const end = new Date(`${String(date).slice(0, 10)}T00:00:00`);
  return Math.max(0, Math.round((end - today) / 86400000));
}

/** "1 day", "3 days": the count with its unit. */
export function dayCount(count) {
  return count === 1 ? _t("1 day") : _t("%s days", count);
}

/**
 * US-19: the same steps as a thin bar, for the cards of a list. The current
 * step carries aria-current, as in WorkflowSteps.
 */
export class StepBar extends Component {
  static template = "real_estate_eg_portal.StepBar";
  static props = {steps: Array};
}
