import {
  Component,
  markup,
  onMounted,
  onWillStart,
  onWillUnmount,
  useExternalListener,
  useRef,
  useState,
} from "@odoo/owl";
import {_t} from "@web/core/l10n/translation";
import {registry} from "@web/core/registry";
import {useService} from "@web/core/utils/hooks";
import {PageTitle, Pager, formatDate, formatMoney} from "./common";

/**
 * US-16 / AC-16.2: the request form, shown over the unit list or the unit
 * page. It sends POST /api/v1/reservations (BR-57) and shows the server's
 * refusal as is.
 */
export class ReserveForm extends Component {
  static template = "real_estate_eg_portal.ReserveForm";
  static props = {
    unit: Object,
    typeLabel: String,
    onSent: Function,
    onClose: Function,
  };

  setup() {
    this.api = useService("real_estate_eg_portal.api");
    this.formatMoney = formatMoney;
    this.dialog = useRef("dialog");
    // Escape closes the dialog; the page behind it does not scroll.
    useExternalListener(window, "keydown", (ev) => {
      if (ev.key === "Escape" && !this.state.sending) {
        this.props.onClose();
      }
    });
    onMounted(() => {
      document.body.classList.add("overflow-hidden");
      const first = this.dialog.el.querySelector(
        "#re_national_id, #re_passport, textarea"
      );
      if (first) {
        first.focus();
      }
    });
    onWillUnmount(() => document.body.classList.remove("overflow-hidden"));
    this.state = useState({
      nationality: "egyptian",
      nationalId: "",
      passport: "",
      note: "",
      sending: false,
      error: "",
      sent: null,
    });
  }

  async send() {
    const state = this.state;
    state.sending = true;
    state.error = "";
    const egyptian = state.nationality === "egyptian";
    try {
      const reservation = await this.api.post("reservations", {
        unit_id: this.props.unit.id,
        nationality: state.nationality,
        national_id: egyptian ? state.nationalId.trim() : "",
        passport_number: egyptian ? "" : state.passport.trim(),
        note: state.note.trim(),
      });
      // The dialog stays open with its thanks; the page behind it reads its
      // list again so the unit shows as requested.
      state.sent = reservation;
      this.props.onSent(reservation);
    } catch (error) {
      state.error = error.message;
    } finally {
      state.sending = false;
    }
  }
}

// US-19: the design shows the units on one page; the pager only appears past this.
const PAGE_SIZE = 48;

/**
 * AC-16.2 / US-17: the available units, filtered, with a photo each (BR-61),
 * and the projects' banners on top.
 */
export class UnitList extends Component {
  static template = "real_estate_eg_portal.UnitList";
  static components = {Pager, PageTitle, ReserveForm};
  static props = {projects: Array, unitTypes: Array};

  setup() {
    this.api = useService("real_estate_eg_portal.api");
    this.formatMoney = formatMoney;
    this.state = useState({
      filters: {
        project_id: "",
        unit_type: "",
        bedrooms: "",
        price_max: "",
        sort: "price_asc",
      },
      page: 1,
      units: [],
      banners: [],
      meta: {page: 1, limit: PAGE_SIZE, total: 0},
      loading: true,
      error: "",
      selected: null,
    });
    onWillStart(() => Promise.all([this.load(), this.loadBanners()]));
  }

  unitTypeLabel(value) {
    const type = this.props.unitTypes.find((t) => t.value === value);
    return type ? type.label : value;
  }

  /** US-19: the "Price up to" choices of the filter bar, in EGP. */
  get priceSteps() {
    return [5_000_000, 9_000_000, 15_000_000].map((value) => ({
      value,
      label: formatMoney(value, "EGP"),
    }));
  }

  /** [value, the choice, the same as the end of "Showing N units · ..."]. */
  get sortChoices() {
    return [
      ["price_asc", _t("Lowest price"), _t("lowest price first")],
      ["price_desc", _t("Highest price"), _t("highest price first")],
      ["area_desc", _t("Largest area"), _t("largest area first")],
    ];
  }

  get sortSummary() {
    return this.sortChoices.find(([key]) => key === this.state.filters.sort)[2];
  }

  async loadBanners() {
    try {
      this.state.banners = (await this.api.get("projects", {limit: 100})).data;
    } catch {
      // The banners are an extra: the list works without them.
      this.state.banners = [];
    }
  }

  async load() {
    const state = this.state;
    state.loading = true;
    state.error = "";
    try {
      const result = await this.api.get("units", {
        ...state.filters,
        page: state.page,
        limit: PAGE_SIZE,
      });
      state.units = result.data;
      state.meta = result.meta;
    } catch (error) {
      state.error = error.message;
    } finally {
      state.loading = false;
    }
  }

  onFilter() {
    this.state.page = 1;
    this.load();
  }

  filterProject(project) {
    this.state.filters.project_id = String(project.id);
    this.onFilter();
  }

  /** US-19: the project chips: the chosen one, and how many units it has. */
  isProject(id) {
    return this.state.filters.project_id === String(id);
  }

  pickProject(id) {
    this.state.filters.project_id = String(id);
    this.onFilter();
  }

  projectCount(id) {
    const project = this.state.banners.find((p) => p.id === id);
    return project ? project.available_units : null;
  }

  get totalAvailable() {
    return this.state.banners.reduce((sum, p) => sum + p.available_units, 0);
  }

  onPage(page) {
    this.state.page = page;
    this.load();
  }

  open(unit) {
    this.state.selected = unit;
  }

  close() {
    this.state.selected = null;
  }

  /** The dialog says thanks itself; the list only refreshes behind it. */
  onSent() {
    this.load();
  }
}

/** BR-62: how often a plan's installments fall due. */
export function frequencyLabel(frequency) {
  return (
    {
      monthly: _t("every month"),
      quarterly: _t("every 3 months"),
      semi_annual: _t("every 6 months"),
      annual: _t("every year"),
    }[frequency] || ""
  );
}

/**
 * US-17 / BR-63: one unit's page: photos, facts, floor plan, the project's
 * plans worked out on its price, the project, and the request form.
 */
export class UnitDetail extends Component {
  static template = "real_estate_eg_portal.UnitDetail";
  static components = {ReserveForm};
  static props = {unitId: Number, unitTypes: Array};

  setup() {
    this.api = useService("real_estate_eg_portal.api");
    this.formatMoney = formatMoney;
    this.formatDate = formatDate;
    this.frequencyLabel = frequencyLabel;
    this.state = useState({
      unit: null,
      photo: 0,
      plan: 0,
      loading: true,
      error: "",
      requesting: false,
    });
    onWillStart(() => this.load());
  }

  async load() {
    try {
      this.state.unit = await this.api.get(`units/${this.props.unitId}`);
    } catch (error) {
      this.state.error = error.message;
    } finally {
      this.state.loading = false;
    }
  }

  get unitTypeLabel() {
    const value = this.state.unit.unit_type;
    const type = this.props.unitTypes.find((t) => t.value === value);
    return type ? type.label : value;
  }

  /** The project's description: HTML sanitized by Odoo (Html field). */
  get description() {
    const html = this.state.unit.project.description;
    return html ? markup(html) : "";
  }

  /** BR-50: the unit's state as the customer sees it. */
  get unitState() {
    const states = {
      available: [_t("Available"), "text-bg-success"],
      on_hold: [_t("On hold"), "text-bg-warning"],
      reserved: [_t("Reserved"), "text-bg-info"],
      sold: [_t("Sold"), "text-bg-secondary"],
      delivered: [_t("Delivered"), "text-bg-secondary"],
    };
    const [label, badge] = states[this.state.unit.state] || [
      this.state.unit.state,
      "text-bg-light",
    ];
    return {label, badge};
  }

  /** The alternative text of the floor plan image. */
  floorPlanAlt(unit) {
    return _t("Floor plan of %s", unit.code);
  }

  /** The label of a gallery thumbnail without a caption. */
  photoLabel(index) {
    return _t("Photo %s", index + 1);
  }

  get currentPlan() {
    return this.state.unit.plans[this.state.plan];
  }

  /** The cheapest start among the plans, for the summary box. */
  get lowestDownPayment() {
    const plans = this.state.unit.plans;
    return plans.length ? Math.min(...plans.map((p) => p.down_payment)) : null;
  }

  /** BR-62: the share of each part of a plan's total, for the bar. */
  planShares(plan) {
    const total = plan.total || 1;
    const installments = plan.total - plan.down_payment - plan.maintenance;
    return [
      ["o_re_bar_down", (100 * plan.down_payment) / total],
      ["o_re_bar_installments", (100 * installments) / total],
      ["o_re_bar_maintenance", (100 * plan.maintenance) / total],
    ];
  }

  showPhoto(index) {
    this.state.photo = index;
  }

  showPlan(index) {
    this.state.plan = index;
  }

  openRequest() {
    this.state.requesting = true;
  }

  closeRequest() {
    this.state.requesting = false;
  }

  /** The dialog says thanks itself and stays open. */
  async onSent() {
    // Read the unit again: its state is the server's word, not ours.
    await this.load();
  }
}

const components = registry.category("public_components");
components.add("real_estate_eg_portal.UnitList", UnitList);
components.add("real_estate_eg_portal.UnitDetail", UnitDetail);
