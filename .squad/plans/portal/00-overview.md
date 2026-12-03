# portal — plan overview

Entry point for the **portal** feature: what customers use, in its own addon
`addons/real_estate_eg_portal/` (v1.1). The backend it builds on (contracts, schedules, and
reservations from Story 11) is the **installments** feature, in `real_estate_eg`.

Each story's input is its intake under `.squad/stories/portal/<NN-slug>/intake.md`. Its plan lives in
a folder with the same name, `.squad/plans/portal/<NN-slug>/plan.md`. `NN` continues the global
sequence after the installments stories (`naming.globalSequence` in `config.yaml`).

## Stories

| NN | File | Title | Tracker id | Depends on |
|----|------|-------|------------|------------|
| 12 | `12-portal-api/plan.md` | Customer portal REST API (v1.1) | — | installments 11 |
| 13 | `13-portal-owl/plan.md` | Customer screens in OWL under `/my/...` (v1.1) | — | 12 |
| 14 | `14-unit-details/plan.md` | Unit photos, plans offered and unit page (v1.1) | — | 13 |
| 15 | `15-workflow-pages/plan.md` | Reservation page and workflows (v1.1) | — | 14 |
| 17 | `17-portal-design/plan.md` | Customer portal redesign (v1.1) | — | 15 |

## Dependency notes

- **The business rules stay in `real_estate_eg`.** The portal addon only exposes them to customers
  (access rights, record rules, controllers, screens) and never edits backend files, so the backend
  installs and works without it.
- **Story 13** calls the Story 12 API from the OWL screens with the browser session.
  `auth="bearer"` accepts a session only for page navigation, not for `fetch()`, so Story 13 adds
  its own auth method on the same `/api/v1/` routes (decided 2026-11-28): a Bearer key if sent,
  otherwise the logged-in portal user's session, with the CSRF token in a header for POST. One API
  for both kinds of client.
- **Story 13 pages** (US-16, BR-59, BR-60): `/my/real-estate/units`, `/reservations`,
  `/contracts`, `/contracts/<id>`, linked from cards on `/my`; one OWL component per page, one API
  service (`real_estate_eg_portal.api`). The auth method is `auth="re_portal_api"`
  (`models/ir_http.py`), CSRF header `X-CSRF-Token`. CI has no Chrome, so no tours: the browser
  side is checked by hand (design note `docs/design-notes/13-portal-owl.md`).
- **Story 14** (US-17, BR-61–BR-63): photos (`real.estate.image`), floor plan, project description
  and plans offered, all added by `real_estate_eg_portal` (`_inherit`); the API serves the images
  under the customer's rights; the unit page `/my/real-estate/units/<id>`.
- **Story 15** (US-18, BR-64–BR-65): a page per reservation and the workflow tracker
  (`WorkflowSteps`, `static/src/js/workflow.js`) on the reservation and contract pages; step dates
  stamped by the portal addon (`confirmed_on`, `reserved_on`, `closed_on`).
