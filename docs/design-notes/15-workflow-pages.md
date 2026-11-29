# 15 — Reservation page and workflows (v1.1)

Why the workflow pages are built the way they are. Spec: US-18, BR-64–BR-65.

## One tracker for both records

Reservations and contracts each have a short, fixed workflow (BR-48, BR-09). One OWL component,
`WorkflowSteps` (`static/src/js/workflow.js`), draws any list of steps; two small functions turn a
reservation or a contract into that list. Each step is `done`, `now`, `stop` or `todo`, so the
template has no business logic, and a third workflow later costs one function.

An ended record (rejected, expired, cancelled) shows the steps it reached, then a red step, and
nothing after it, so the customer sees how far it went: a request rejected after the agent
confirmed it reads Requested ✓, Agent confirmed ✓, Rejected ✗. Which step was reached is read
from the dates (a reservation with a reservation date was reserved), not from the final state,
which only says how it ended; with two rules from the workflow itself: an expired reservation was
held, so it reached at least Agent confirmed (also when it predates the step dates), and a
cancelled contract reached at most Confirmed, because a delivered contract cannot be cancelled
(a delivery date typed before a cancellation does not count).

The current step moves: a ring grows and fades around a dot that breathes (CSS only, two keyframe
animations). Viewers who ask their system for reduced motion get a still step
(`prefers-reduced-motion`). The current step also carries `aria-current="step"` and the words
"in progress", so the state does not depend on the animation or on colour.

## Step dates

A contract already has its dates: created, confirmed (`confirmation_date`), delivered
(`delivery_date`). It lacked only its end; a reservation had only its request date and its hold
date. The portal addon adds `confirmed_on`, `reserved_on`, `closed_on` to reservations and
`closed_on` to contracts, and stamps them in `write` when the state changes. Every state change of
a reservation already goes through `write` as superuser (the buttons, the expiry job), so one
override catches them all, without touching `real_estate_eg`. The stamp is written as superuser, as
the state is.

Reading the dates back from the chatter's tracking values was rejected: it depends on tracking
staying on, costs a query per record, and customers may not read every message. The cost of
stamping is that reservations made before this version have no step dates: their tracker shows the
steps without dates.

## What the reservation page shows

- **The agent's name**, read as superuser (customers have no access to users); only the name.
- **The identity sent with the request**, with at least half the number and at least four
  characters hidden (`29901•••••••17`): enough for the customer to recognise it, not enough to be
  useful on a shared screen. The full number never leaves the server.
- **The unit's details** only while the customer may still see the unit (the unit rule, BR-50):
  once it is held or sold for someone else, the page shows its code and "no longer offered".
- **Never the agent's note** (`note` is staff-only since Story 12, BR-56).

## What the contract page adds

"What happens next" depends on the state: waiting for the manager (draft); the next line to pay
and what is overdue (confirmed, delivered); fully paid (closed); cancelled. The next line to pay is
the first line by due date that is not paid, not cancelled and not overdue; a line not invoiced yet
counts with its whole amount, an invoiced one with what is left on its invoice. The overdue total
now comes from the API in the same answer, instead of the page reading every overdue line page by
page.

## Testing

`HttpCase` tests check the API (dates stamped by real transitions, masking, no note, unit hidden
when taken, contract next line and closing), the page route and who may open it. CI has no Chrome,
so the components were checked in the private OWL harness against a fake API: every reservation
state and three contract states, the tracker classes, the next box and the links (89 checks).

## Explain-back questions

Answer in your own words in [`../learning-log.md`](../learning-log.md#story-15--reservation-page-and-workflows).

1. Why are step dates stamped in `write()` instead of being read back from the chatter's tracking values?
2. A cancelled contract shows at most Confirmed, even with a delivery date typed. Why?
3. The current step moves. What does a viewer who asked for reduced motion, or who uses a screen reader, get instead?
