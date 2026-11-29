"""Demo of the customer portal (v1.1): the projects' portal settings and the
reservations of the two demo customers, in every state of the workflow.

Called once from demo/real_estate_portal_demo.xml (a <function> tag), only
when the module is installed with demo data, after real_estate_eg's own demo
(its company, projects, units, customers and contracts). Same pattern as
real_estate_eg/demo/real_estate_demo.py: the module's own methods do the work,
so the demo follows the business rules.
"""

import base64
from datetime import timedelta

from odoo import fields
from odoo.tools import file_open

DEMO = "real_estate_eg.demo_"


def load(env):
    """Called by real.estate.reservation._demo_load_portal()."""
    ref = env.ref
    company = ref(DEMO + "company_nile_heights")
    env = (
        env["real.estate.reservation"]
        .with_company(company)
        .with_context(
            allowed_company_ids=[company.id],
            # As a portal request: the customer is not made a follower, so the
            # staff chatter sends them no e-mail (Story 12).
            mail_create_nosubscribe=True,
        )
        .env
    )
    salma, karim = ref(DEMO + "user_salma"), ref(DEMO + "user_karim")
    _project_settings(env, salma, karim)

    mona, youssef = ref(DEMO + "customer_mona"), ref(DEMO + "customer_youssef")
    Reservation = env["real.estate.reservation"].sudo()

    def request(customer, unit, note=False):
        # BR-57: what the portal's request form sends.
        return Reservation.create(
            {
                "partner_id": customer.id,
                "unit_id": ref(DEMO + "unit_" + unit).id,
                "note": note,
                "customer_nationality": customer.nationality,
                "customer_national_id": customer.national_id,
            }
        )

    today = fields.Date.context_today(Reservation)
    # The demo holds last a month, not the company's 3 days (BR-53), so a demo
    # database kept for a few days still shows them held.
    month_hold = {"date_expiry": today + timedelta(days=30)}

    # Youssef: a hold that ended yesterday (BR-53), expired by the nightly
    # job's own method. Made first, so the job expires only this one.
    expired = request(youssef, "cbp_a03_0701")
    expired.with_user(salma).action_agent_confirm()
    expired.write({"date_expiry": today - timedelta(days=1)})
    Reservation._cron_expire(today)

    # Mona: a request waiting for the agent's call.
    request(mona, "hnc_b08_1202", "Prefers a call after 5 pm.")
    # Mona: a request the agent confirmed; the unit is on hold for her.
    on_hold = request(mona, "pss_b06_0001")
    on_hold.with_user(karim).action_agent_confirm()
    on_hold.write(month_hold)

    # Mona and Youssef ask for the same chalet; the agent confirms
    # Youssef and rejects Mona; Youssef pays the reservation amount.
    lost = request(mona, "pss_b01_0202")
    won = request(youssef, "pss_b01_0202")
    won.with_user(karim).action_agent_confirm()
    lost.with_user(karim).action_reject()
    # BR-52: the payment of the reservation amount is not part of the
    # demo's accounting, so the reserved state is written directly.
    won.write({"state": "reserved", **month_hold})

    # Youssef: a reservation turned into a draft contract (BR-54).
    converted = request(youssef, "pss_b05_0002")
    converted.with_user(karim).action_agent_confirm()
    converted.write({"state": "reserved"})
    converted.with_user(karim).action_create_contract()


def _project_settings(env, salma, karim):
    """BR-51 / BR-61 / BR-62: each project's agent, reservation amount,
    portal description and the plans it is sold with; a floor plan for
    the unit with its own photos."""
    ref = env.ref

    def plans(*codes):
        return [(6, 0, [ref(DEMO + "plan_" + code).id for code in codes])]

    ref(DEMO + "project_hnc").write(
        {
            "user_id": salma.id,
            "reservation_amount": 100_000,
            "plan_template_ids": plans("std_8q", "ext_10q"),
            "portal_description": "<p>A gated compound of apartments and "
            "duplexes around a central park in New Cairo: 18 buildings on 42 "
            "feddans, a club house, schools and a commercial strip.</p>",
        }
    )
    ref(DEMO + "project_pss").write(
        {
            "user_id": karim.id,
            "reservation_amount": 150_000,
            "plan_template_ids": plans("sahel_7q", "cash"),
            "portal_description": "<p>Chalets and twin houses on the North "
            "Coast, first row on a private beach, with pools and a marina "
            "walk.</p>",
        }
    )
    ref(DEMO + "project_cbp").write(
        {
            "user_id": salma.id,
            "reservation_amount": 200_000,
            "plan_template_ids": plans("biz_5m", "cash"),
            "portal_description": "<p>Offices and retail in a business park "
            "with parking, a food court and 24-hour security.</p>",
        }
    )
    with file_open(
        "real_estate_eg_portal/static/img/demo/floor_plan_3br.png", "rb"
    ) as image:
        ref(DEMO + "unit_hnc_b08_1202").floor_plan = base64.b64encode(image.read())
