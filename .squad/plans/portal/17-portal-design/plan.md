# 17 — Customer portal redesign (v1.1)

- **Feature:** `portal`
- **Intake:** `.squad/stories/portal/17-portal-design/intake.md`
- **Branch:** `story/17-portal-design`, pull request into **`release/1.1`** (never `main`)
- **Status:** code and tests written 2026-12-02; waits for the maintainer's look in the browser

---

## Prerequisites

- `story/17-portal-design` created from `release/1.1` at `e4ac5f4` (walk-through fixes merged).
- Local Odoo in WSL (`make test ARGS=--http-port=8029`, `make demo`, `make run DB=re_demo`).

## Story Goal

US-19: the approved mockup, built with Bootstrap 5 and Odoo's portal classes. BR-66, BR-67.

**Prime constraint:** only `real_estate_eg_portal`, only the customer-facing look. No existing test
is edited.

## What changes (and why it is safe)

| File | Change | Why earlier stories are unaffected |
|---|---|---|
| `static/src/xml/portal_components.xml` | new markup of every page; new templates `PageTitle`, `StepBar`, `HomeSummary` | same components, same props, same API calls |
| `static/src/js/*.js` | `home_summary.js` (new); helpers `paidPercent`, `initials`; `StepBar`; open/closed reservations; schedule tabs; project chips | the workflow builders (`reservationSteps`, `contractSteps`) are untouched |
| `static/src/scss/portal.scss` | cards, chips, tiles, step bar, schedule | the pulse and `prefers-reduced-motion` rules stay |
| `views/portal_templates.xml` | menu on every page; summary mount on `/my` | the cards and counters stay |
| `controllers/main.py` | `GET /contracts` list items give the details (`next_installment`, `overdue_amount`, `steps`) | add-only JSON fields |
| `tests/test_portal_redesign.py` (new) | below | — |

## Steps

1. Mockup agreed (8 screens). **Done.**
2. Components and styles. **Done.**
3. Contract list fields. **Done.**
4. Tests, `make lint`. **Done** (see the progress file).
5. Maintainer: look at every page as `mostafa` and `youssef` on `re_demo`. **Pending.**

## Tests

| Test | Covers |
|---|---|
| `test_ac_19_1_home_mounts_the_summary_for_customers_only` | AC-19.1 |
| `test_ac_19_2_pages_have_the_menu_with_the_current_page` | AC-19.2 |
| `test_ac_19_3_contract_list_has_next_payment_and_overdue` | AC-19.3 |
| `test_ac_19_4_new_components_are_in_the_bundles` | AC-19.4 |
