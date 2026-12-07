# Real Estate Installments (Egypt) — Odoo 19

[![CI](https://github.com/MAbdallaDev/odoo-real-estate-eg/actions/workflows/ci.yml/badge.svg)](https://github.com/MAbdallaDev/odoo-real-estate-eg/actions/workflows/ci.yml)
[![Odoo 19.0](https://img.shields.io/badge/Odoo-19.0%20Community-714B67)](https://www.odoo.com/documentation/19.0/)
[![License: LGPL-3](https://img.shields.io/badge/license-LGPL--3-blue)](LICENSE)
[![Tests: 201](https://img.shields.io/badge/tests-201%20passing-brightgreen)](addons/real_estate_eg/tests/)
[![Coverage: 96%](https://img.shields.io/badge/coverage-96%25-brightgreen)](#quality-gates)
[![Odoo Apps](https://img.shields.io/badge/Odoo%20Apps-free%20download-714B67)](https://apps.odoo.com/apps/modules/19.0/real_estate_eg)

`real_estate_eg` is an Odoo 19 Community addon for Egyptian real-estate developers who sell
units on installment plans and then have to collect them.

In Egypt a unit is rarely paid in cash: the buyer pays a down payment, then years of
quarterly or monthly installments, a maintenance deposit at delivery, and late fees on
anything overdue. Odoo has no concept of any of this, so every implementation partner
rebuilds it. This module does it once, on top of standard Odoo accounting.

> **Status: v1.1.1** — reservations, the customer portal and Arabic / right to left are released
> on top of v1.0. Every story shipped through a reviewed pull request, and `real_estate_eg` is
> listed free on the
> [Odoo Apps store](https://apps.odoo.com/apps/modules/19.0/real_estate_eg). See the
> [Roadmap](#roadmap) and the [changelog](CHANGELOG.md).

![A 1-minute click-through of v1.1: reservations, the customer portal and Arabic](docs/images/demo-v1.1.gif)

*A 1-minute click-through of v1.1: a customer finds a unit in the portal and asks for it, the
agent confirms, the manager marks it reserved and makes the contract, then the customer's
contract page and the same screens in Arabic. Built from real screenshots of `make demo`,
one caption per screen.*

<details>
<summary>The v1.0 click-through (contracts, collections, cheques, import, PDF)</summary>

![A 60-second click-through of the v1 demo data](docs/images/demo.gif)

</details>

## What v1 does

- **Contracts** for project units, moving through draft → confirmed → delivered → closed,
  or cancelled with the developer's retention computed from real payments.
- **Payment schedules** generated from plan templates: down payment, N installments
  (monthly or quarterly), whole pounds with the rounding difference on the last line, and
  the maintenance deposit as its own scheduled amount.
- **Invoicing through standard accounting:** each line becomes a customer invoice on its due
  date, booked to customer advances; paid and outstanding amounts are read from real
  payments.
- **Collections:** overdue lines flagged nightly, late fees computed from payment history
  (re-running the job never double-charges), an at-risk flag, due-this-month, overdue and
  aging views.
- **Post-dated cheques** (شيكات آجلة): each cheque the buyer hands over is tracked on its
  schedule line, held → deposited → cleared or bounced, with a "to deposit" list. Status
  only: accounting alone decides what is paid.
- **Security:** sales agents see only their own contracts; collections officers and
  accountants read everything; multi-company aware.
- **Bilingual contract PDF**, Arabic and English side by side.
- **Unit import** from CSV or Excel: matched by unit code, so it can be re-run without
  duplicates; all or nothing, with every bad row reported by row number and reason.
- **Demo data:** an invented developer, *Nile Heights Developments*, with fifteen months of
  history.

## What v1.1 adds

- **Reservations** (حجز) before the contract: a customer's request goes to the project's sales
  agent, who confirms it and puts the unit on hold; the manager marks it reserved once the
  reservation amount is paid, and the agent turns it into a draft contract. Holds expire
  nightly; requests waiting on a unit close once its contract is confirmed.
- **A second addon, `real_estate_eg_portal`**, for customers (Odoo portal users):
  - a **REST API** under `/api/v1/` (Odoo API keys, JSON errors, OpenAPI at
    `/api/v1/openapi.json`): available units, reservation requests, the customer's
    reservations, contracts and installments;
  - **portal pages** under `/my/real-estate/` built with OWL on the same API (the browser
    session plus a CSRF header): units with photos and project banners, a page per unit with
    its gallery, floor plan and the project's payment plans worked out on its price, the
    request form, and a page per reservation and per contract showing where it stands;
  - **staff fields** for the portal: photos, floor plan, project description and the plans
    each project is sold with.
- **A designed customer experience**: a home summary with the next payment, the customer's unit and
  open requests; cards with pale state pills; workflow steps; a unit list you can filter by top
  price and sort; a contract page with its schedule progress and a maintenance deposit note.
- **Arabic and right to left**, for staff and customers: both addons are fully translated,
  names a developer types (project, location, plan, photo caption) are translatable, the portal
  has a language button in its header, and the API and pages answer in the language the
  customer chose.
- Customers see only their own records, through Odoo access rights and record rules; staff
  notes and collections figures stay internal. `real_estate_eg` works without the portal addon.

The full specification — business rules `BR-xx`, user stories `US-xx` with acceptance
criteria, and the invented developer whose numbers become the demo data and test
fixtures — is in [`docs/business-requirements.md`](docs/business-requirements.md).

## Screenshots

### New in v1.1

| | |
|---|---|
| ![The customer's home: next payment, her unit and open requests](docs/images/v11-portal-home.png) | ![A unit page: photos, facts and the plans worked out on its price](docs/images/v11-portal-unit-page.png) |
| The customer's home: next payment, her unit and open requests | A unit page: photos, facts and the plans worked out on its price |
| ![The agent confirms a request: the unit is on hold](docs/images/v11-agent-hold.png) | ![The customer's reservation page: every step reached](docs/images/v11-portal-reservation.png) |
| The agent confirms a request: the unit is on hold | The customer's reservation page: every step reached |
| ![A contract page: paid, what is left, the next payment](docs/images/v11-portal-contract.png) | ![The same portal in Arabic, right to left](docs/images/v11-arabic-portal.png) |
| A contract page: paid, what is left, the next payment | The same portal in Arabic, right to left |
| ![The contract page in Arabic](docs/images/v11-arabic-contract.png) | ![Staff screens in Arabic: fields, buttons and states](docs/images/v11-arabic-backend.png) |
| The contract page in Arabic | Staff screens in Arabic: fields, buttons and states |

### v1.0 (backend)

| | |
|---|---|
| ![A confirmed contract and its schedule](docs/images/10-contract-confirmed.png) | ![Contracts in every state](docs/images/10-contracts-all-states.png) |
| A confirmed contract: the down payment invoiced at once, 32 quarterly installments | The manager's view: contracts in every state, one at risk |
| ![Overdue lines with days past due and late fees](docs/images/10-overdue.png) | ![Overdue amounts by project and aging bucket](docs/images/10-aging-pivot.png) |
| Overdue lines: days past due, late fee, aging bucket | Overdue amounts by project and aging bucket |
| ![Post-dated cheques in every state](docs/images/10-cheques.png) | ![The unit import dialog](docs/images/10-import-dialog.png) |
| Post-dated cheques: held, deposited, cleared, bounced | Unit import from CSV or `.xlsx` |
| ![Arabic and English contract, page 1](docs/images/08-contract-example-a-page-1.png) | ![Arabic and English contract, last page](docs/images/08-contract-example-c-last-page.png) |
| The contract PDF, Arabic and English side by side | The schedule table and signatures |

## Try it with demo data

To read about it without installing anything, see its
[Odoo Apps page](https://apps.odoo.com/apps/modules/19.0/real_estate_eg). To run it, after the
[quick start](#quick-start):

```bash
make demo                    # fresh database re_demo: Nile Heights + the portal customers, Arabic loaded
make run DB=re_demo          # http://localhost:8019
```

Log in as one of the five people of Chapter 6 (all invented). Every demo password is `demo`:
these accounts are for a local demo database only.

| Login | Person | Role | Try |
|---|---|---|---|
| `salma` | Salma Adel | Sales agent | Create a contract and generate its schedule; she sees only her own contracts |
| `karim` | Karim Nabil | Sales agent | The other agent: none of Salma's contracts |
| `omar` | Omar Fathy | Sales manager | Confirm, deliver or cancel a contract; **Configuration → Import Units** |
| `hoda` | Hoda Samir | Collections officer | **Collections**: due this month, overdue, aging, at risk, cheques to deposit |
| `tarek` | Tarek Mansour | Accountant | Register a payment on an invoice and watch the line turn paid |

The demo company has contracts in every state, overdue and at-risk lines, billed late fees
and cheques in every state, dated back from the day it is installed. Tests never use it.

With `real_estate_eg_portal` (v1.1), two customers have a portal account; open
`http://localhost:8019/my` and log in as one of them (password `demo`):

| Login | Customer | Try |
|---|---|---|
| `mostafa` | Mostafa Abdallah | Available Units (photos, a unit page with plans and a floor plan: HNC-B08-1202), send a request; My Reservations: one waiting, one confirmed by the agent (on hold), one rejected; My Contracts: a contract paid on time |
| `youssef` | Youssef Kamel | My Reservations: reserved, expired, converted into a draft contract; My Contracts: that draft, and a confirmed contract with overdue lines |

To call the API as a customer: as an administrator, in developer mode, tick
**Settings → General Settings → API Keys → Customers can generate API Keys**; log in as
`mostafa`, open `http://localhost:8019/my/security?debug=1`, click **New API Key** and confirm
with the password `demo`; then
`curl -H "Authorization: Bearer <key>" http://localhost:8019/api/v1/units`.

## Requirements

- Linux, or Windows with **WSL2 (Ubuntu)** — every command below works unchanged there
- Python **3.12** (Odoo 19 supports 3.10+) with `python3-venv` and `python3-dev`
- PostgreSQL **16**, plus build headers for Odoo's requirements:
  `build-essential libpq-dev libldap2-dev libsasl2-dev`
- **wkhtmltopdf 0.12.6.1 with patched Qt** (for PDF reports)
- **An Arabic font: Noto Naskh Arabic** (for the Arabic / English contract PDF). On Debian /
  Ubuntu it is in `fonts-noto-core`: `sudo apt install fonts-noto-core`, then
  `fc-list | grep "Noto Naskh Arabic"` must list it. Without it wkhtmltopdf prints the Arabic
  letters apart. The CI image installs it too ([`docker/Dockerfile.ci`](docker/Dockerfile.ci)).
- **Node.js + npm** (for `rtlcss`, which Odoo needs to show Arabic right to left). `make setup`
  installs `rtlcss` into `.tools/` and every `make` target puts it on `PATH`. Without it Arabic
  pages still show, but left to right.
- Docker (only to reproduce CI locally)

## Quick start

```bash
# 1. A Postgres role for Odoo: not a superuser, allowed to create databases
sudo -u postgres createuser --createdb --pwprompt odoo19_real_estate

# 2. Store its password in ~/.pgpass so neither Odoo nor dropdb asks for it
#    (read -s keeps the password off the screen and out of shell history)
read -rsp 'Password: ' P; echo; printf 'localhost:5432:*:odoo19_real_estate:%s\n' "$P" >> ~/.pgpass; unset P
chmod 600 ~/.pgpass

# 3. Clone, then build everything: Odoo 19 source, venv, requirements, odoo.conf, git hook
git clone https://github.com/MAbdallaDev/odoo-real-estate-eg.git
cd odoo-real-estate-eg
make setup          # then set admin_passwd in odoo.conf

# 4. Run
make run            # http://localhost:8019 → Apps → "Real Estate Installments (Egypt)"
```

`make setup` clones Odoo 19 Community into `odoo-src/`, creates `venv/` and installs `rtlcss` into
`.tools/`; all three are gitignored and rebuilt, never copied. `odoo.conf` is created from
[`odoo.conf.example`](odoo.conf.example) and is gitignored too.

### Accounting setup

Before the first contract is confirmed:

1. **Chart of accounts.** For an Egyptian company, install Odoo's Egyptian localisation
   (`l10n_eg`). It is recommended, not required: the module works with any chart
   ([why](docs/design-notes/04-accounting-link.md#adr-l10n_eg-is-not-a-dependency)).
2. **Two liability accounts** — customer advances and maintenance deposits — picked in
   *Settings → Real Estate*. Confirmation is refused until both are set.
3. **Outstanding Receipts** on the bank journal's incoming payment method. Without it a
   registered payment has no journal entry, and no line ever shows paid.
4. **A late fees income account** (e.g. *Other Income*) in *Settings → Real Estate →
   Collections*, next to the late fee rate (1 % a month), cap (10 %), grace period (7 days)
   and at-risk days (60). These are illustrative values: 12 % a year is above the Civil Code
   cap, so set them with your lawyer
   ([why](docs/design-notes/05-late-fees.md#open-questions)).

## Daily commands

| Command | What it does |
|---|---|
| `make rtlcss` | Install `rtlcss` in `.tools/` (also part of `make setup`) |
| `make run` | Odoo on database `re_dev`, port 8019 (`ARGS="..."` passes extra options) |
| `make demo` | Fresh `re_demo` database with the demo data of both addons and Arabic loaded (so the language button shows); fails on any warning in the log |
| `make demo-ci` | The same demo install inside Docker, exactly as CI checks it |
| `make test` | Fresh `re_test` database, installs the module, runs its tests, checks the log |
| `make coverage` | The same tests under `coverage.py`, then the coverage report |
| `make test-ci` | The same test run inside Docker, exactly as CI runs it |
| `make lint` | Every pre-commit check on all files |
| `make shell` | Odoo Python shell on `re_dev` |
| `make release-apps` | Rebuild and push the `19.0` branch the Odoo Apps store reads (`DRY_RUN=1` only builds) |
| `make help` | List the targets |

### Releasing

Work lands on `main` through pull requests. The Odoo Apps store reads the `19.0` branch,
and it finds a module only in its own folder at the **root** of the repository, while here
the modules live in `addons/`. So `19.0` is not a copy of `main`: it is generated, holding
only `real_estate_eg/` and `real_estate_eg_portal/` (byte for byte the same as on `main`),
`LICENSE` and a README pointing back here. Never commit to it by hand.

After a release is merged and tagged:

```bash
make release-apps
```

It builds `19.0` from `origin/main` without touching your working tree, and does nothing if
`19.0` is already up to date. Then press **Scan** on the repository in the Odoo Apps
dashboard; until then the store keeps showing the previous release.

## Quality gates

- **Tests** — 201 tests (144 in `real_estate_eg`, 57 in `real_estate_eg_portal`), all run as real
  agent, manager, collections, accountant or portal users, never as admin, and never relying on
  demo data. `make test` fails if a test fails, if the log contains any `WARNING`, `ERROR` or
  `CRITICAL` line, or if no test of this module ran at all
  ([`scripts/check_odoo_log.sh`](scripts/check_odoo_log.sh)).
- **Coverage** — 96 % of the 1,797 statements in `real_estate_eg` (97 %) and
  `real_estate_eg_portal` (95 %) together, measured at v1.1.1 with all 201 tests
  (`make coverage`; the tests, the demo loaders and the manifests are not counted). It is a
  local report: CI runs the tests but does not enforce a minimum.
- **Traceability** — every user story `US-01`…`US-19` has at least one test naming it; a
  pre-commit hook ([`scripts/check_us_tests.sh`](scripts/check_us_tests.sh)) fails otherwise.
- **Lint** — the OCA pre-commit stack, pinned to the versions OCA uses for Odoo 19: `ruff`,
  `pylint-odoo` (OCA's mandatory checks), `oca-checks-odoo-module`,
  `oca-fix-manifest-website`, `prettier` with the XML plugin, and basic file checks. It runs
  on every commit.
- **CI** — GitHub Actions runs the lint and the tests (Postgres 16 + the official Odoo 19
  image, both pinned by digest) on every push and pull request. `main` changes only through
  pull requests with green CI.
- **Performance** — a one-million-line load test in a separate database
  ([`scripts/perf/`](scripts/perf/README.md), never in CI); the Overdue list's query plan before
  and after its index is in the
  [design note](docs/design-notes/07-collections-performance.md#performance-s071--s073).

## Design notes

One per story: what was built, why this way, the alternatives, the tests and the negative
checks that proved them.

| # | Note | In one line |
|---|---|---|
| 01 | [Environment and module skeleton](docs/design-notes/01-environment.md) | Odoo source + venv, the Makefile, OCA lint, CI in Docker, a clean-log rule |
| 02 | [Core models, views, states and access rights](docs/design-notes/02-core-models.md) | Projects, units, contracts; one live contract per unit enforced in the database |
| 03 | [Payment plans and the schedule generator](docs/design-notes/03-schedule-generator.md) | Whole-pound schedules that sum exactly to the price |
| 04 | [Accounting link](docs/design-notes/04-accounting-link.md) | Invoices per line, payment state from accounting, closing and cancellation money |
| 05 | [Overdue lines, late fees and the at-risk flag](docs/design-notes/05-late-fees.md) | Late fees from payment history, so the nightly job is idempotent |
| 06 | [Record rules](docs/design-notes/06-record-rules.md) | Agents see their own contracts; multi-company |
| 07 | [Collections screens and query performance](docs/design-notes/07-collections-performance.md) | The collections lists, and their query plans on one million lines |
| 08 | [Bilingual Arabic / English contract PDF](docs/design-notes/08-bilingual-pdf.md) | Arabic and English side by side in one QWeb report |
| 09 | [Post-dated cheques](docs/design-notes/09-post-dated-cheques.md) | A state machine in `write()`; cheque status is information only |
| 10 | [Ship v1.0.0](docs/design-notes/10-ship.md) | Unit import, demo data that replays history, the release checklist |
| 11 | [Reservations](docs/design-notes/11-reservations.md) | A hold before the contract; one held reservation per unit, enforced in the database |
| 12 | [Customer portal REST API](docs/design-notes/12-portal-api.md) | Odoo API keys, portal record rules, JSON errors; one documented `sudo()` |
| 13 | [Portal pages in OWL](docs/design-notes/13-portal-owl.md) | One API for both clients: a key, or the browser session with a CSRF header |
| 14 | [Unit photos, plans offered and unit page](docs/design-notes/14-unit-details.md) | Images served under the customer's rights; plans worked out by the schedule generator |
| 15 | [Reservation page and workflows](docs/design-notes/15-workflow-pages.md) | One tracker for reservations and contracts; step dates stamped on state change |
| 17 | [Customer portal redesign](docs/design-notes/17-portal-design.md) | Same components, new markup; add-only API fields for the cards, matched to the design page by page |
| 18 | [Arabic and right to left](docs/design-notes/18-portal-arabic.md) | Translation files, translatable names, the language the customer chose, `rtlcss` |
| 19 | [QA round fixes](docs/design-notes/19-qa-fixes.md) | What the release test found and how each bug was fixed |

## Possible next

Deliberately left out of v1; each is described, with what it would touch, in
[Chapter 7](docs/business-requirements.md#7-beyond-v1) of the business requirements.

- **Revenue recognition at delivery** — planned for a later release. v1 books every installment to
  customer advances and records no revenue (BR-43); moving advances to revenue at delivery
  needs an agreed accounting treatment.
- **ETA e-invoicing** through Odoo's `l10n_eg_edi_eta` (OAuth2 client-credentials token,
  signed documents, preproduction vs production environments); needs a registered taxpayer's
  credentials and a tax advisor on how unit sales are treated.
- **Post-dated cheque accounting** — journals for cheques under collection, entries on
  deposit and bounce.
- **Importing existing contracts** with their schedules and payment history.
- **Late-fee waiver**, **broker commissions**, **discounts and plan-based pricing**,
  **resale / assignment**, **developer-delay rights**.
- **Online payment** (Fawry, Paymob, InstaPay), **multi-currency**, a contract link without
  login, login by mobile number + OTP.
- (Reservations, the customer portal and its REST API are in v1.1.)

## Roadmap

| # | Story | Status |
|---|---|---|
| 01 | Environment and module skeleton | done |
| 02 | Core models, views, states and access rights | done |
| 03 | Payment plan templates and the schedule generator | done |
| 04 | Accounting link: invoices, payment state, closing and cancellation money | done |
| 05 | Overdue lines, late fees and the at-risk flag | done |
| 06 | Record rules: agents see their own contracts; multi-company | done |
| 07 | Collections screens and query performance | done |
| 08 | Bilingual Arabic / English contract PDF | done |
| 09 | Post-dated cheques | done |
| 10 | Ship v1.0.0: unit import, demo data | done |
| 11 | v1.1: reservations | done (v1.1.0) |
| 12 | v1.1: customer portal REST API (`real_estate_eg_portal`) | done (v1.1.0) |
| 13 | v1.1: portal pages in OWL, session + CSRF auth | done (v1.1.0) |
| 14 | v1.1: unit photos, plans offered, unit page | done (v1.1.0) |
| 15 | v1.1: reservation page and workflows | done (v1.1.0) |
| 16 | v1.1: portal demo data, release notes; local test and release 1.1.0 | done (v1.1.0) |
| 17 | v1.1: customer portal redesign, matched to the design | done (v1.1.0) |
| 18 | v1.1: Arabic and right to left | done (v1.1.0) |
| 19 | v1.1: QA round fixes | done (v1.1.0) |

## How this is built

Each story has a written intake and plan in [`.squad/`](.squad/) whose Done Criteria
become the tests, one branch and one pull request per story, and a design note in
[`docs/design-notes/`](docs/design-notes/) explaining why it is built that way.

**Built with AI assistance.** Every story starts from a written spec and plan; an AI
coding assistant helps implement it, and every change is reviewed and merged by the
maintainer. Mistakes caught in review are logged in
[`docs/learning-log.md`](docs/learning-log.md), with the maintainer's own explanation of
each story.

## License

[LGPL-3](LICENSE), the same license as Odoo Community addons.
