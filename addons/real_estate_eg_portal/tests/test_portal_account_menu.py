import re

from odoo.tests import HttpCase, new_test_user, tagged

AGENT = "real_estate_eg.group_real_estate_agent"


@tagged("post_install", "-at_install")
class TestPortalAccountMenu(HttpCase):
    """US-19 (v1.1): a customer's addresses and password are in the user
    menu, not cards on the home. Staff keep Odoo's home as it is. The
    browser is not run in CI (design note 13): these tests check what the
    server serves."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.agent = new_test_user(cls.env, login="re_menu_agent", groups=AGENT)
        cls.customer = new_test_user(
            cls.env, login="re_menu_customer", groups="base.group_portal"
        )

    def _page(self, user, url):
        self.authenticate(user.login, user.login)
        self.env.flush_all()
        response = self.url_open(url)
        self.env.invalidate_all()
        self.assertEqual(response.status_code, 200)
        return response.text

    @staticmethod
    def _cards(page):
        """The links of the cards of the home (not those of the menus)."""
        return re.findall(r'o_portal_index_card[^>]*>\s*<a href="([^"]+)"', page)

    def test_ac_19_9_customer_home_has_no_address_or_security_card(self):
        cards = self._cards(self._page(self.customer, "/my"))
        self.assertNotIn("/my/addresses", cards)
        self.assertNotIn("/my/security", cards)
        # The invoices card stays.
        self.assertTrue(any(href.startswith("/my/invoices") for href in cards), cards)

    def test_ac_19_9_customer_menu_has_addresses_and_password(self):
        page = self._page(self.customer, "/my")
        self.assertIn('href="/my/addresses" role="menuitem"', page)
        self.assertIn('href="/my/security" role="menuitem"', page)
        self.assertIn("o_logout", page)  # Log out is still there
        # ... and on the other pages too, as the menu is in every header.
        page = self._page(self.customer, "/my/account")
        self.assertIn('href="/my/addresses" role="menuitem"', page)
        self.assertIn('href="/my/security" role="menuitem"', page)

    def test_ac_19_9_the_pages_stay_odoos_own(self):
        self.assertIn("/my/addresses", self._page(self.customer, "/my/addresses"))
        self.assertIn("/my/security", self._page(self.customer, "/my/security"))

    def test_ac_19_9_staff_home_is_unchanged(self):
        page = self._page(self.agent, "/my")
        cards = self._cards(page)
        self.assertIn("/my/addresses", cards)
        self.assertIn("/my/security", cards)
        self.assertNotIn('href="/my/addresses" role="menuitem"', page)
        self.assertNotIn('href="/my/security" role="menuitem"', page)
