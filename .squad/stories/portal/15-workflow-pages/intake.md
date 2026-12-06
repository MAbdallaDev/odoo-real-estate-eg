# Story intake — 15-workflow-pages

> **Source:** manual entry (no tracker). Rules, user story and acceptance criteria below are pasted
> from `docs/business-requirements.md` (v1.1 scope change, 2026-11-29). If they ever disagree, that
> document wins.

---

## Feature

- **Feature name (display):** Customer portal (addon `real_estate_eg_portal`)
- **Feature slug (folder under `plans/`):** `portal`

## Tracker (metadata only)

- **Tracker type:** `none`
- **Work item id:** `15-workflow-pages`

---

## Title

Reservation page and workflows (v1.1)

---

## Description

My Reservations listed the requests, but a request had no page of its own, and neither the
reservation nor the contract page said which step it had reached. The maintainer asked for a page
per reservation and, on the reservation and contract pages, the workflow with every step's name,
where the record stands, and the current step moving.

**Prime constraint (maintainer):** no file of `real_estate_eg` changes; the v1, Story 11–14 and fix
tests pass **unchanged**; Story 12 API clients only get new fields.

### Decisions (maintainer, 2026-11-29)

- Design = the mockup (private artifact, screens 6b and 8): tracker, current step pulsing, "what
  happens next" box, unit card, details, side box per state.
- The contract gets the same tracker: Draft → Confirmed → Delivered → Closed; cancelled is a red
  stop.
- The identity sent with a request is shown masked. The agent's note is not shown (BR-56).
- The release becomes Story 16.

---

## Acceptance criteria

### User story

**US-18 — See where my reservation and contract stand *(v1.1)***
*As a **customer**, I want a page for each reservation and contract that shows which step it has
reached and what happens next, so that I know what to do without calling the sales office.*

### Business rules

| ID | Rule |
|---|---|
| BR-64 | Workflow on the portal: reservation Requested → Agent confirmed → Reserved → Contract, contract Draft → Confirmed → Delivered → Closed; dates of the steps reached; current step highlighted and moving (not with reduced motion); rejected / expired / cancelled = red step after the last one reached. Reservation step dates stamped by the system (none for older reservations). |
| BR-65 | A page per reservation: workflow, next step, unit (details only while visible), dates, amount, agent's name, masked identity, never the agent's note. The contract page adds the workflow and the next step (next line to pay, overdue). API details give the same data. Another customer's reservation → not found. |

### Acceptance criteria

- **AC-18.1** Reservation details: step dates (stamped on state change), agent, nationality, masked
  identity, unit details while visible; no note.
- **AC-18.2** Closed request on a unit taken by someone else: unit code, no unit details.
- **AC-18.3** Contract details: step dates (closing stamped), next line to pay, overdue total.
- **AC-18.4** Reservation page for its customer; another's → 404; staff → `/my`. *(manual: the
  tracker in a browser.)*
- **AC-18.5** US-15 to US-17 suites unchanged.

### Endpoints and pages

| Method | Path | AC |
|---|---|---|
| GET | `/api/v1/reservations/<id>` (now with `steps`, `agent`, `nationality`, `identity`, `unit_details`) | AC-18.1, AC-18.2 |
| GET | `/api/v1/contracts/<id>` (now with `steps`, `next_installment`, `overdue_amount`) | AC-18.3 |
| page | `/my/real-estate/reservations/<id>` (`ReservationDetail`) | AC-18.4 |
| page | `/my/real-estate/contracts/<id>` (`ContractDetail` + `WorkflowSteps`) | AC-18.3 |

---

## Dependencies

- **Blocked by / related ids:** 14-unit-details (merged), fix/portal-integration (merged, PR #21).

## Out of scope

- Cancelling a request from the portal; payment online; notifications to the customer.
- Back-filling step dates of reservations made before this version (from the chatter's tracking).
