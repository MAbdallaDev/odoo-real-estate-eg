# Changelog

All notable changes to `real_estate_eg` are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow Odoo's module
numbering: `19.0.x.y.z` in the manifest, tagged `vx.y.z` in git.

## [Unreleased]

## [1.1.1] - 2026-12-07

### Fixed

- The "New reservation request" to-do is now written in the sales agent's language, not in the
  language of whoever made the request.

### Changed

- Odoo Apps pages: a cover image for each app; the backend page is "part 1 of 2" and links to the
  portal; a new store page for `real_estate_eg_portal` ("part 2 of 2") with its own cover,
  screenshots and tour GIF; the backend page has a tour GIF, install steps and a support section.
- `real_estate_eg_portal` 19.0.1.3.2: manifest `images` (cover) only, no code change.
- New v1.1 screenshots and demo GIF: in the README, and six screenshots on the Odoo Apps
  store page.
- Odoo Apps store page and module README now describe v1.1 (reservations, Arabic, the portal
  addon) and no longer list the portal as missing.
- `make release-apps` now builds the `19.0` Odoo Apps branch with both modules,
  `real_estate_eg` and `real_estate_eg_portal`, each in its own folder at the root.

## [1.1.0] - 2026-12-06

### Added

- **v1.1 — reservations** (US-14, BR-47–BR-54): requested → agent confirmed (unit on hold) →
  reserved (reservation amount paid) → converted into a draft contract; rejection and nightly
  expiry; one held reservation per unit; contracts refuse a unit held for someone else; each
  project has a sales agent and a reservation amount; requests waiting on a unit are rejected
  once its contract is confirmed.
- **v1.1 — `real_estate_eg_portal`**, a new addon for customers (portal users):
  - REST API under `/api/v1/` with Odoo API keys, JSON errors, pagination and an OpenAPI file
    (US-15, BR-55–BR-58);
  - portal pages in OWL on the same API, with the browser session and a CSRF header
    (US-16, BR-59–BR-60);
  - photos, floor plans, project descriptions, plans offered per project and a unit page
    with the plans worked out on its price (US-17, BR-61–BR-63);
  - a page per reservation and the workflow of reservations and contracts (US-18,
    BR-64–BR-65);
  - portal record rules: customers read only their own records; staff notes and collections
    figures stay internal;
  - demo data: two portal customers with reservations in every state, photos and plans.
- CI: a second job installs both addons with their demo data (`make demo-ci`).
- **v1.1 — a new look for the customer pages** (US-19, BR-66–BR-67, Story 17), matched page by
  page to the design: the company name and the Home / Units / Reservations / Contracts menu in
  the header; a home summary (next payment, my unit, open requests, projects, account tiles) and
  a read-only My account page; pale state pills; workflow steps with a note under the current
  one; contract cards with the unit photo and a maintenance deposit note; a contract page with
  its schedule progress; a unit list with a top-price filter and a sort.
  Only add-only API fields: `next_installment`, `overdue_amount`, `installments_count`,
  `unit_image_url`, `maintenance_left`, `lines_total`, `lines_paid`, `open_installments`,
  `has_open_deposit`, `last_due_date`, `price_paid` (contracts), `my_request_id`,
  `other_requests` (units) and the `price_max` and `sort` parameters of `GET /units`.
  A customer's addresses and password moved from cards on the home into the user menu ("My
  addresses", "Password"); the Invoices card stays and staff keep Odoo's home (AC-19.9).
- **v1.1 — Arabic and right to left** (BR-68, BR-69, Story 18): Arabic translations of
  `real_estate_eg` and of `real_estate_eg_portal` (no term left untranslated, wording from
  `docs/translation-glossary.md`); project name and location, payment plan name and photo
  caption are translatable fields; the schedule's line names and the English column of the
  contract PDF follow the reader's language; a language button in the portal header; the API
  and the pages follow the language chosen on the page; `rtlcss` is installed by `make setup`
  and found by every `make` target, so Arabic pages are right to left.
- Demo data: a second photo for Capital Business Park and Palm Shores Sahel, project
  descriptions as XML records (so they are translated), customer names without "Fictional".

- Odoo Apps listing: the module icon (`static/description/icon.png`, 100×100 like Odoo's own
  apps, with its SVG source), the store page (`static/description/index.html`) with real
  screenshots of the demo database, and a cover image in the manifest's `images`.
- `make release-apps` (`scripts/release_apps.sh`): builds the `19.0` branch the store reads,
  with the module at the repository root where the store looks for it, from `origin/main`
  without touching the working tree; README → Releasing explains when to run it.

### Fixed

- **QA round on release 1.1** (Story 19):
  - PUT, DELETE and PATCH on an API path answered an HTML 405 page; they now answer the JSON
    error `method_not_allowed` (BR-58).
  - The portal counted the maintenance deposit in "paid", so a contract could read 4,617,000
    paid on a 4,275,000 price. The pages now use `price_paid`, which leaves the deposit out.
  - A payment of another customer, or one already used by another open reservation, could be
    linked to a reservation (it was refused only when the manager reserved). It is now refused
    when it is linked (BR-52).
  - A negative project reservation amount and a negative number of bedrooms were accepted by
    the forms (the import wizard refused them). Both are refused now.
  - The error for a refused cheque or reservation state change named the states in English for
    an Arabic user. It reads the translated state names.
  - Upgrading a database that already holds a negative reservation amount or bedroom count
    fails until those values are set to 0 (the new checks are database constraints).
- A translation route override without `@route()` logged a warning; the footer language button
  is hidden with `t-if`, not replaced (the OCA check refuses `position="replace"`).
- The Odoo Apps page showed `â` in place of 16 arrows, dashes and quotes: the store reads
  `static/description/index.html` without UTF-8. They are now HTML entities (`&rarr;`,
  `&mdash;`, `&ldquo;`, `&rdquo;`), so the file is plain ASCII.

## [1.0.1] - 2026-11-25

### Fixed

- Typing in a schedule-line picker, such as the cheque form's **Schedule Line** field, raised
  `Cannot convert real.estate.installment.name to SQL because it is not stored`: the line's
  label is computed and translated, so the default name search could not run. The model now
  declares `_rec_names_search = ["contract_id"]`, so a line is found by its contract's
  reference. Picking from the dropdown was never affected. Found by walking the module by
  hand; the suite had no test that searched a model by name, and now has one.

## [1.0.0] - 2026-11-25

First release, for Odoo 19.0 Community. Every feature traces to the business requirements
(`docs/business-requirements.md`) and was built in its own reviewed pull request, with a
plan in `.squad/` and a design note in `docs/design-notes/`.

### Added

- **Environment** (Story 01): Odoo 19 from source in a venv, `make` targets, the OCA
  pre-commit stack, CI with Postgres 16 and the official Odoo 19 image, and a rule that a
  test run fails on any warning in the log.
- **Core models** (Story 02): projects, units, contracts with states draft → confirmed →
  delivered → closed or cancelled, contract references from a sequence, one live contract
  per unit enforced in the database, customers with nationality and national ID, groups and
  access rights for agents, managers, collections officers and accountants (US-01, US-09,
  US-10, US-11).
- **Payment plans and schedules** (Story 03): plan templates and a schedule generator in
  whole pounds, the rounding difference on the last line, the maintenance deposit as its
  own line (US-02).
- **Accounting link** (Story 04): one customer invoice per line on its due date, posted to
  customer advances or maintenance deposits with no tax; paid and outstanding read from
  accounting; closing paid contracts; retention and credit notes on cancellation (US-03,
  US-12).
- **Late fees** (Story 05): a nightly job flags overdue lines and computes late fees from the
  payment history (1 % a month, simple, capped at 10 %, after a 7-day grace), so re-running
  it never double-charges; an at-risk flag; billing late fees (US-05).
- **Record rules** (Story 06): agents see only their own contracts and schedules;
  multi-company rules on every model (US-06).
- **Collections** (Story 07): due-this-month, overdue, aging pivot and at-risk screens, with
  their query plans measured on one million lines (US-04).
- **Bilingual contract PDF** (Story 08): Arabic and English side by side, with an Arabic
  font in the CI image (US-07).
- **Post-dated cheques** (Story 09): cheques on schedule lines, held → deposited → cleared
  or bounced, replacement of bounced cheques, a "to deposit" list; status only (US-13).
- **Unit import** (Story 10): CSV or `.xlsx`, matched by unit code so it can be re-run, all
  or nothing, every bad row reported with its row number and reason (US-08).
- **Demo data** (Story 10): Nile Heights Developments with five users, three projects, 24
  units, five plans and contracts in every state, replayed from fifteen months of history;
  `make demo`.
- **Release checks** (Story 10): every user story named by a test (pre-commit hook),
  `make coverage` (97 %), screenshots and a 60-second demo GIF in the README.

[1.0.0]: https://github.com/MAbdallaDev/odoo-real-estate-eg/releases/tag/v1.0.0
