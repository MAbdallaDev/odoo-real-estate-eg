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
 * the workflow is complete; `stop` is {label, date} when it ended early,
 * placed after the last step reached.
 */
function buildSteps(order, dates, current, stop = null) {
  const steps = order.map(([key, label], index) => ({
    key,
    label,
    date: index <= current ? dates[key] || null : null,
    status: index < current ? "done" : index === current ? "now" : "todo",
  }));
  if (stop) {
    const at = Math.min(current + 1, steps.length - 1);
    for (let index = 0; index < steps.length; index++) {
      steps[index].status = index <= current ? "done" : "todo";
    }
    steps[at] = {key: "stop", label: stop.label, date: stop.date, status: "stop"};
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
  // Rejected or expired: after the last step it reached.
  const reached = dates.reserved ? 2 : dates.agent_confirmed ? 1 : 0;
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
  const reached = dates.delivered ? 2 : dates.confirmed ? 1 : 0;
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
