# Story intake — 17-portal-design

> **Source:** manual entry (no tracker). Rules, user story and acceptance criteria below are pasted
> from `docs/business-requirements.md` (v1.1 scope change, 2026-12-02). If they ever disagree, that
> document wins.

---

## Feature

- **Feature name (display):** Customer portal (addon `real_estate_eg_portal`)
- **Feature slug (folder under `plans/`):** `portal`

## Tracker (metadata only)

- **Tracker type:** `none`
- **Work item id:** `17-portal-design`

---

## Title

Customer portal redesign (v1.1)

---

## Description

After the manual walk-through of 2026-12-02 the maintainer asked for a better look for every
customer page: a home summary, cards instead of tables, the steps of a request on its card, project
chips, and no "0 bedrooms" on offices and shops. The maintainer approved an 8-screen mockup.

**Prime constraint:** the customer-facing look only. No file of `real_estate_eg` changes, no
existing test changes, every rule of BR-55 to BR-65 stays (masked identity, "a request, not a
booking", hold and expiry texts, the moving step with reduced motion, `aria-current`, the meaning
of `amount_left` and `amount_residual`). No new API field unless a screen needs one: add-only.

### Decisions (maintainer, 2026-12-02)

- Build with Bootstrap 5 and Odoo's portal classes and the existing OWL components and API.
- The /my summary comes from the existing endpoints.
- Better demo photos are a separate story after this one (Story 18).

---

## Acceptance criteria

### User story

**US-19 — A clearer look for my pages *(v1.1)***
*As a **customer**, I want my portal pages to show what matters first (what I pay next, where my
requests stand) in a clean, consistent layout, so that I do not have to read tables to find it.*

### Business rules

| ID | Rule |
|---|---|
| BR-66 | The customer pages share one look: a menu (Home, Units, Reservations, Contracts) with the current page marked; a summary on `/my` with the **next payment** (the earliest next installment of the customer's live contracts), the customer's unit with what is paid, and the open requests (of the 5 allowed); the unit list with project chips and cards; reservations as cards (open first, closed after) with their steps; contracts as cards; a contract page with what is paid, left and overdue, the next payment and a schedule filtered by All / To pay / Paid / Overdue. Presentation only: the data, rules and texts of BR-55 to BR-65 do not change. |
| BR-67 | A unit's bedrooms are shown only when it has some (offices and shops have none). The contract list gives each contract's next installment and overdue amount, as the contract's own endpoint does (add-only). |

### Acceptance criteria

- **AC-19.1** `/my` mounts the summary for customers, not for staff; the cards stay.
- **AC-19.2** Every portal page of this addon has the menu and marks its own entry (`aria-current`).
- **AC-19.3** The contract list gives `next_installment` and `overdue_amount`, equal to the
  contract's own endpoint; the existing fields stay.
- **AC-19.4** The new components and styles are in the frontend bundles; the unit card hides 0
  bedrooms. *(manual: the look, in a browser, as `mostafa` and `youssef`.)*
- **AC-19.5** The US-15 to US-18 suites pass unchanged.
