import {Component} from "@odoo/owl";
import {_t} from "@web/core/l10n/translation";
import {formatDate} from "./common";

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
function buildSteps(order, dates, current, stop = null) {
  const steps = order.map(([key, label], index) => ({
    key,
    label,
    date: index <= current ? dates[key] || null : null,
    status: index < current ? "done" : index === current ? "now" : "todo",
  }));
  if (stop) {
    const reached = steps
      .slice(0, current + 1)
      .map((step) => ({...step, status: "done"}));
    return [
      ...reached,
      {key: "stop", label: stop.label, date: stop.date, status: "stop"},
    ];
  }
  return steps;
}

/** BR-48: Requested → Agent confirmed → Reserved → Contract. */
export function reservationSteps(reservation) {
  const dates = reservation.steps || {};
  const order = [
    ["requested", _t("Requested")],
    ["agent_confirmed", _t("Agent confirmed")],
    ["reserved", _t("Reserved")],
    ["converted", _t("Contract")],
  ];
  const position = {requested: 0, agent_confirmed: 1, reserved: 2, converted: 4};
  const state = reservation.state;
  if (state in position) {
    return buildSteps(order, {...dates, converted: dates.closed}, position[state]);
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
    ["confirmed", _t("Confirmed")],
    ["delivered", _t("Delivered")],
    ["closed", _t("Closed")],
  ];
  const position = {draft: 0, confirmed: 1, delivered: 2, closed: 4};
  if (contract.state in position) {
    return buildSteps(order, dates, position[contract.state]);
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

/**
 * US-19: the same steps as a thin bar, for the cards of a list. The current
 * step carries aria-current, as in WorkflowSteps.
 */
export class StepBar extends Component {
  static template = "real_estate_eg_portal.StepBar";
  static props = {steps: Array};
}
