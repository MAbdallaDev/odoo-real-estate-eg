import re

from odoo.tests import HttpCase, new_test_user, tagged
from odoo.tools import file_open

AGENT = "real_estate_eg.group_real_estate_agent"


@tagged("post_install", "-at_install")
class TestPortalRedesign(HttpCase):
    """US-19 (v1.1): the redesigned customer pages. The browser is not run in
    CI (design note 13), so these tests check what the server serves: the
    home summary mount, the page menu, the contract list's new fields and the
    components in the frontend bundles."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.agent = new_test_user(cls.env, login="re_design_agent", groups=AGENT)
        cls.customer = new_test_user(
            cls.env, login="re_design_customer", groups="base.group_portal"
        )
        project = cls.env["real.estate.project"].create(
            {"name": "Design Heights", "code": "DSH", "user_id": cls.agent.id}
        )
        unit = cls.env["real.estate.unit"].create(
            {
                "code": "DSH-0101",
                "project_id": project.id,
                "unit_type": "office",
                "bedrooms": 0,
                "area": 60,
                "list_price": 3_660_000,
            }
        )
        cls.contract = cls.env["real.estate.contract"].create(
            {
                "partner_id": cls.customer.partner_id.id,
                "unit_id": unit.id,
                "user_id": cls.agent.id,
                "date": "2026-01-10",
            }
        )

    def _login(self, user):
        self.authenticate(user.login, user.login)

    def _open(self, url, **kwargs):
        self.env.flush_all()
        response = self.url_open(url, **kwargs)
        self.env.invalidate_all()
        return response

    def test_ac_19_1_home_mounts_the_summary_for_customers_only(self):
        """The summary (next payment, unit, requests) is a component on /my,
        for customers; staff get no real-estate block."""
        self._login(self.customer)
        page = self._open("/my").text
        self.assertIn('<owl-component name="real_estate_eg_portal.HomeSummary"', page)
        self.assertIn("/my/real-estate/units", page)  # the cards stay
        self.assertIn("Welcome back,", page)  # the design's home title
        # The menu is on /my too, with Home as the current page.
        self.assertIn("o_re_header_nav", page)  # ... in the header
        self.assertIn('class="o_re_nav"', page)
        self.assertIn("Account", page)  # the title over the invoice / address tiles
        home = re.search(r'<a [^>]*href="/my"[^>]*>', page)
        self.assertIn('aria-current="page"', home.group(0))

        self._login(self.agent)
        page = self._open("/my").text
        self.assertNotIn("real_estate_eg_portal.HomeSummary", page)
        self.assertNotIn("Welcome back,", page)
        self.assertNotIn("o_re_header_nav", page)

    def test_ac_19_2_pages_have_the_menu_with_the_current_page(self):
        """Every page carries the Home / Units / Reservations / Contracts menu
        and marks its own entry (aria-current)."""
        self._login(self.customer)
        for url, current in (
            ("/my/real-estate/units", "/my/real-estate/units"),
            ("/my/real-estate/reservations", "/my/real-estate/reservations"),
            ("/my/real-estate/contracts", "/my/real-estate/contracts"),
        ):
            with self.subTest(url=url):
                page = self._open(url).text
                self.assertIn('class="o_re_nav"', page)
                link = re.search(rf'<a [^>]*href="{current}"[^>]*>', page).group(0)
                self.assertIn('aria-current="page"', link)

    def test_ac_19_3_contract_list_has_next_payment_and_overdue(self):
        """The contract list gives each contract's next installment and
        overdue amount (add-only: the existing fields stay), so a card shows
        them without a call per contract."""
        self._login(self.customer)
        response = self._open("/api/v1/contracts")
        self.assertEqual(response.status_code, 200, response.text)
        (item,) = response.json()["data"]
        self.assertEqual(item["id"], self.contract.id)
        for key in (
            "price",
            "amount_paid",
            "price_paid",
            "amount_left",
            "amount_outstanding",
        ):
            self.assertIn(key, item)
        self.assertIn("next_installment", item)
        self.assertEqual(item["overdue_amount"], 0)
        # Same values as the contract's own endpoint.
        detail = self._open(f"/api/v1/contracts/{self.contract.id}").json()
        self.assertEqual(item["next_installment"], detail["next_installment"])
        self.assertEqual(item["overdue_amount"], detail["overdue_amount"])

    def test_ac_19_3_price_paid_leaves_out_the_maintenance_deposit(self):
        """The percent of the price paid never counts the deposit, which is
        not part of the price (QA: 4,617,000 paid of a 4,275,000 price)."""
        self._login(self.customer)
        detail = self._open(f"/api/v1/contracts/{self.contract.id}").json()
        deposit_paid = sum(
            self.contract.sudo()
            .installment_ids.filtered(lambda line: line.line_type == "maintenance")
            .mapped("amount_paid")
        )
        self.assertEqual(detail["price_paid"], detail["amount_paid"] - deposit_paid)

    def test_ac_19_5_wrong_method_is_json(self):
        """BR-58: PUT or DELETE on an API path is a JSON 405, not HTML."""
        self._login(self.customer)
        for method in ("PUT", "DELETE", "PATCH"):
            with self.subTest(method=method):
                response = self.opener.request(
                    method, self.base_url() + "/api/v1/contracts/1"
                )
                self.assertEqual(response.status_code, 405)
                self.assertEqual(response.json()["error"]["code"], "method_not_allowed")

    def test_ac_19_4_new_components_are_in_the_bundles(self):
        """The summary, the step bar and the new styles are in the frontend
        bundles; the unit card hides 0 bedrooms (offices, retail)."""
        self._login(self.customer)
        page = self._open("/my").text
        scripts = re.findall(r'src="(/web/assets/[^"]*\.js)"', page)
        styles = re.findall(r'href="(/web/assets/[^"]*\.css)"', page)
        self.assertTrue(scripts and styles, "no asset bundle on the page")
        js = "".join(self._open(url).text for url in scripts)
        for name in (
            "real_estate_eg_portal.HomeSummary",
            "real_estate_eg_portal.StepBar",
            "real_estate_eg_portal.PageTitle",
            "aria-current",
        ):
            with self.subTest(name=name):
                self.assertIn(name, js)
        css = "".join(self._open(url).text for url in styles)
        for name in ("o_re_chip", "o_re_stepbar", "prefers-reduced-motion"):
            with self.subTest(name=name):
                self.assertIn(name, css)

    def test_ac_19_5_zero_bedrooms_are_hidden(self):
        """BR-67: offices and shops (0 bedrooms) show no bedroom count, on the
        unit card, the unit page, the request dialog and the reservation page."""
        with file_open(
            "real_estate_eg_portal/static/src/xml/portal_components.xml"
        ) as template:
            source = template.read()
        # The card, the unit page, the request dialog, the reservation page.
        self.assertEqual(source.count("unit.bedrooms > 0"), 4)

    def test_ac_19_6_bedrooms_filter_is_n_or_more(self):
        """The bedrooms filter reads "N or more" (the select shows 1+ ... 5+)."""
        project = self.contract.unit_id.project_id
        self.env["real.estate.unit"].create(
            [
                {
                    "code": f"DSH-BED-{count}",
                    "project_id": project.id,
                    "unit_type": "apartment",
                    "bedrooms": count,
                    "area": 100,
                    "list_price": 5_000_000,
                }
                for count in (1, 2, 3)
            ]
        )
        self._login(self.customer)

        def codes(bedrooms):
            url = f"/api/v1/units?project_id={project.id}&bedrooms={bedrooms}"
            return sorted(u["code"] for u in self._open(url).json()["data"])

        self.assertEqual(codes(2), ["DSH-BED-2", "DSH-BED-3"])
        self.assertEqual(codes(3), ["DSH-BED-3"])
        self.assertEqual(len(codes(1)), 3)
        self.assertEqual(len(codes(0)), 3)  # 0 or more: all of them

    def test_ac_19_7_units_show_requests_without_naming_anyone(self):
        """A unit a customer asked for shows their request (so the page offers
        "view" instead of "Request"); other customers only see how many
        requests wait, never whose."""
        project = self.contract.unit_id.project_id
        unit = self.env["real.estate.unit"].create(
            {
                "code": "DSH-REQ-1",
                "project_id": project.id,
                "unit_type": "apartment",
                "bedrooms": 2,
                "area": 100,
                "list_price": 5_000_000,
            }
        )
        other = new_test_user(
            self.env, login="re_design_other", groups="base.group_portal"
        )
        reservation = self.env["real.estate.reservation"].create(
            {"partner_id": other.partner_id.id, "unit_id": unit.id}
        )

        def marks(user):
            self._login(user)
            listed = self._open(f"/api/v1/units?project_id={project.id}").json()
            [row] = [u for u in listed["data"] if u["code"] == "DSH-REQ-1"]
            detail = self._open(f"/api/v1/units/{unit.id}").json()
            for key in ("my_request_id", "other_requests"):
                self.assertEqual(row[key], detail[key])
            self.assertNotIn(other.partner_id.name, str(detail))
            return row["my_request_id"], row["other_requests"]

        self.assertEqual(marks(other), (reservation.id, 0))
        # Another customer: no request of their own, one waiting.
        self.assertEqual(marks(self.customer), (None, 1))

    def test_ac_19_8_my_account_shows_details_then_the_form(self):
        """A customer's /my/account shows their details with an Edit button;
        the form opens only with ?edit=1. The user menu has My account."""
        self._login(self.customer)
        page = self._open("/my/account").text
        self.assertIn("/my/account?edit=1", page)
        self.assertNotIn('name="address_form"', page)
        self.assertIn('href="/my/account"', page)  # My account in the user menu
        self.assertNotIn('href="/my/home" role="menuitem"', page)

        page = self._open("/my/account?edit=1&redirect=/my/account").text
        self.assertIn('name="address_form"', page)
