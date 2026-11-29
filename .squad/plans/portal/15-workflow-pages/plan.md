# 15 — Reservation page and workflows (v1.1)

- **Feature:** `portal`
- **Intake:** `.squad/stories/portal/15-workflow-pages/intake.md`
- **Branch:** `story/15-workflow-pages`, pull request into **`release/1.1`** (never `main`)
- **Status:** code and tests written 2026-11-29; not yet tested locally by the maintainer

---

## Prerequisites

- `story/15-workflow-pages` created from `origin/release/1.1` at `2fce02a` (Story 14 and the
  integration fixes merged, CI green).
- No local Odoo: tests run in GitHub CI. Local checks: `py -3.12 -m pre_commit run --all-files`
  and the private OWL harness (`docs/private/owl-harness/`).

## Story Goal

US-18: a page per reservation, and the workflow of reservations and contracts with the current
step moving. BR-64, BR-65.

**Prime constraint:** no file of `real_estate_eg` changes. No existing test is edited.

## What changes (and why it is safe)

| File | Change | Why earlier stories are unaffected |
|---|---|---|
| `models/real_estate_reservation.py` | reservation `confirmed_on`, `reserved_on`, `closed_on`; contract `closed_on`; stamped in `write` after a state change, as superuser | new fields only; the state change itself is unchanged |
| `controllers/main.py` | `/reservations/<id>` and `/contracts/<id>` give details (`steps`, agent, masked identity, unit details; next line to pay, overdue) | additive JSON fields; lists unchanged |
| `controllers/openapi.py` | `ReservationDetails`, `ContractDetails` | the route test still passes (no new route) |
| `controllers/portal.py`, `views/portal_templates.xml` | `/my/real-estate/reservations/<id>` page, breadcrumb | new route |
| `static/src/js/workflow.js` (new) | `WorkflowSteps` component, step builders, days left | — |
| `static/src/js/my_records.js`, `xml`, `scss` | `ReservationDetail`; list links to it; contract tracker and next box; overdue total from the API | the contract page keeps its schedule, pager and filter |
| `tests/test_workflow_pages.py` (new) | tests below | — |

## Steps

1. Mockup agreed (screens 6b, 8). **Done.**
2. Step dates and API. **Done.**
3. Tracker component, reservation page, contract tracker. **Done.**
4. Tests; OWL harness 89/89 (tracker states, next box, links). **Done.**
5. Spec US-18, BR-64–BR-65; intake, plan, design note. **Done.**
6. Independent review, CI green.
7. Maintainer: walk through a reservation from request to contract on a local Odoo and watch the
   tracker. **Pending (rule 1).**

## Tests

| Test | Covers |
|---|---|
| `test_us_18_reservation_details` | AC-18.1, BR-65 (masked identity, no note) |
| `test_ac_18_steps_are_stamped` | AC-18.1, BR-64 |
| `test_ac_18_closed_request_on_a_unit_taken_by_another` | AC-18.2 |
| `test_ac_18_mask` | BR-65 |
| `test_us_18_contract_details` | AC-18.3, BR-64 (closing stamped on cancel) |
| `test_ac_18_reservation_page` | AC-18.4 |
| **the earlier suites, unchanged** | AC-18.5 |

## Done Criteria

- [ ] AC-18.1 – AC-18.5 green in CI; CI log clean.
- [ ] `git diff origin/release/1.1 -- addons/real_estate_eg/` empty; no existing test changed.
- [ ] Maintainer's local check (step 7).
