import {Component} from "@odoo/owl";
import {_t} from "@web/core/l10n/translation";

/** US-16: what the portal pages share: formats, labels, the pager. */

function locale() {
  // A lang Intl does not know (e.g. "sr@latin") would throw: use the default.
  const lang = (document.documentElement.lang || "").replace("_", "-");
  try {
    return Intl.NumberFormat.supportedLocalesOf(lang).length ? lang : undefined;
  } catch {
    return undefined;
  }
}

/** An amount in whole units, e.g. "EGP 6,525,000". */
export function formatMoney(amount, currency) {
  const number = new Intl.NumberFormat(locale(), {maximumFractionDigits: 0}).format(
    amount || 0
  );
  return currency ? `${currency} ${number}` : number;
}

/**
 * A date or datetime from the API ("2026-11-28" or "2026-11-28 22:30:00").
 * Odoo sends datetimes in UTC: they are shown on the customer's local day.
 */
export function formatDate(value) {
  if (!value) {
    return "";
  }
  const text = String(value);
  const date =
    text.length > 10
      ? new Date(`${text.slice(0, 10)}T${text.slice(11, 19)}Z`)
      : new Date(`${text}T00:00:00`);
  return date.toLocaleDateString(locale(), {
    year: "numeric",
    month: "short",
    day: "numeric",
  });
}

/** A date as month and year, e.g. "Nov 2033". */
export function formatMonth(value) {
  if (!value) {
    return "";
  }
  return new Date(`${String(value).slice(0, 10)}T00:00:00`).toLocaleDateString(
    locale(),
    {year: "numeric", month: "short"}
  );
}

/** BR-48: a reservation's state, its label and its badge colour. */
export function reservationState(state) {
  const states = {
    requested: [_t("Requested"), "text-bg-secondary"],
    agent_confirmed: [_t("Agent confirmed"), "text-bg-info"],
    reserved: [_t("Reserved"), "text-bg-warning"],
    converted: [_t("Converted"), "text-bg-success"],
    rejected: [_t("Rejected"), "text-bg-danger"],
    expired: [_t("Expired"), "text-bg-secondary"],
  };
  const [label, badge] = states[state] || [state, "text-bg-light"];
  return {label, badge};
}

/** BR-09: a contract's state. */
export function contractState(state) {
  const states = {
    draft: [_t("Draft"), "text-bg-secondary"],
    confirmed: [_t("Confirmed"), "text-bg-info"],
    delivered: [_t("Delivered"), "text-bg-success"],
    closed: [_t("Closed"), "text-bg-success"],
    cancelled: [_t("Cancelled"), "text-bg-danger"],
  };
  const [label, badge] = states[state] || [state, "text-bg-light"];
  return {label, badge};
}

/** A schedule line: paid, overdue or still to pay. Read from the line's
 * state: a line not invoiced yet has nothing left on an invoice, yet it is
 * not paid. */
export function installmentState(line) {
  if (line.state === "cancelled") {
    return {label: _t("Cancelled"), badge: "text-bg-secondary"};
  }
  if (line.state === "paid") {
    return {label: _t("Paid"), badge: "text-bg-success"};
  }
  if (line.is_overdue) {
    return {label: _t("Overdue"), badge: "text-bg-danger"};
  }
  if (line.amount_paid > 0) {
    return {label: _t("Partly paid"), badge: "text-bg-warning"};
  }
  return {label: _t("To pay"), badge: "text-bg-secondary"};
}

/** BR-58: Previous / Next over a paginated list ({page, limit, total}). */
export class Pager extends Component {
  static template = "real_estate_eg_portal.Pager";
  static props = {meta: Object, onChange: Function};

  get pageCount() {
    return Math.max(1, Math.ceil(this.props.meta.total / this.props.meta.limit));
  }
}

/** US-19: how much of a contract's price is paid, in whole percent. */
export function paidPercent(contract) {
  return contract.price
    ? Math.min(100, Math.round((100 * contract.amount_paid) / contract.price))
    : 0;
}

/** US-19: the initials of a name, for the avatar ("Karim Nabil" → "KN"). */
export function initials(name) {
  return (name || "")
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((word) => word[0].toUpperCase())
    .join("");
}

/** US-19: the title of a page and its one line of help. */
export class PageTitle extends Component {
  static template = "real_estate_eg_portal.PageTitle";
  static props = {slots: Object, class: {type: String, optional: true}};
}
