# 17 — Customer portal redesign (v1.1)

Why the redesign is built the way it is. Spec: US-19, BR-66–BR-67.

## Same components, new markup

The pages were already one OWL component each, reading the API. The redesign keeps that: the
components, their props and the API calls stay, so the Story 13–15 tests and behaviour stay. What
changes is the template of each page, a few helpers, and the styles. Bootstrap 5 and Odoo's portal
classes do the layout; a small block in `portal.scss` adds what Bootstrap lacks (cards with a
rounded border, project chips, a thin step bar). Colours come from the theme variables (`$primary`,
`$success`, ...), not fixed values, so a website colour change re-skins the pages.

## The home summary

`/my` is Odoo's page, so the summary is one more component (`HomeSummary`, mounted with
`<owl-component>` above Odoo's cards) that reads the contracts and reservations lists. The next
payment is the earliest next installment over the customer's confirmed or delivered contracts. If
a call fails the summary stays hidden: the cards below still work, and `/my` never breaks because
of an extra.

## One add-only API change

A contract card shows the next payment and the overdue amount. Those were only in the contract's
own endpoint, so a list of twenty contracts would need twenty more calls. The list now serializes
its items with the same function as the detail (`_contract_details`): extra fields, nothing
removed (AC-19.3). The cost is one search per contract on a page of at most 20.

## Smaller choices

- **Project chips instead of banners and a select.** The chips show how many units each project
  has (from the existing `/projects` endpoint). The photo banners are gone from the list; the
  photos stay on the unit cards.
- **Reservations: open first.** The state filter is replaced by two groups; each open request
  shows the steps (`StepBar`, built by the same `reservationSteps` as the page tracker, with
  `aria-current` on the current one). The steps are Requested → Agent call → Pay & reserve →
  Contract: the agent call is where a request stands (it reads "Agent confirmed" once done), the
  payment where a held unit stands, the contract where a paid reservation stands. A contract's
  tracker reads "Confirmed · paying" while paying and "Fully paid" at the end.
- **Schedule tabs.** To pay (the default) / Paid / All / Overdue. Overdue asks the server (`overdue=1`); To pay
  and Paid filter the loaded page (up to 100 lines).
- **Bedrooms** show only when above 0.
- **Requested units.** A unit the customer has an open request on shows "Requested" (a link to the
  request) instead of the Request button, on the list and the unit page. Other customers' requests
  that wait for the agent are shown as a count only ("2 other requests are waiting"): the unit
  list and page add `my_request_id` and `other_requests`. The count is read as superuser (the
  record rules hide other customers' requests); it reveals no name, amount or date.
- **Bedrooms filter is "N or more".** The select shows 1+ ... 5+ and `GET /units?bedrooms=N` now
  returns units with N or more bedrooms (it was an exact match). Add-only for API clients that
  asked for an exact count and got more units than before: they can read `bedrooms` per unit.
- **Built later, once the maintainer asked:** the mockup's "price up to" and "sort by" (the
  parameters `price_max` and `sort` of `GET /units`), the unit photo on contract cards
  (`unit_image_url`) and the maintenance deposit note (`maintenance_left`). Each is an add-only
  field or parameter; without them the API answers as before.

## Matching the design, page by page

After the first redesign the maintainer compared each page with the design and asked for the
differences one page at a time (2026-12-05). The components and routes did not change:

- **Header and home.** The company name replaces Odoo's placeholder logo; the menu sits in the
  header on every portal page; the customer's name shows in a pill with their avatar. `/my` says
  "Welcome back, <first name>", uses the full width, and shows summary cards ("Installment N of M"
  from `installments_count`, "project · place" on My unit, open requests named by their next
  step), the projects with their cover, and Odoo's Invoices card (a customer's addresses and password are in the user menu, as "My addresses" and "Password", not on the home). My account is a
  read page with an Edit button (Odoo's form opens with `?edit=1`).
- **Units.** Top-price filter and price sort, "Showing N units", 48 units per page, 150 px photos.
- **Reservations.** Pale state pills (rejected and expired have their own colours), grey and amber
  next-step boxes, round step markers with a note under the current step ("now · 28 days left"),
  and "Days left" only while a hold runs.
- **Contracts.** Unit photo and maintenance deposit note on the list; on the page a paid bar, a
  bigger next payment with the days left, one schedule card (To pay / Paid / All, overdue lines
  marked red) and progress notes taken from `lines_total`, `lines_paid`, `open_installments`,
  `has_open_deposit` and `last_due_date`.
- **One page colour** from the header down, and pale pills for the state of a unit on the home.

## "Paid" is paid against the price

The QA round found a contract card reading 4,617,000 paid on a 4,275,000 price: `amount_paid`
includes the maintenance deposit, which is not part of the price. The percent and the "paid"
figures now read `price_paid` (an add-only field: `amount_paid` minus what was paid on the
deposit lines). See note 19.

## Testing

`HttpCase` tests check what the server serves: the summary mount, the menu, the contract list
fields, the components and styles in the bundles. CI has no Chrome, so the look itself is checked
by the maintainer in the browser.

## Explain-back questions

1. Why does the summary hide itself when an API call fails, instead of showing an error?
2. Why is the contract list change safe for the Story 12 API clients?
3. Why are colours taken from theme variables instead of fixed values?
