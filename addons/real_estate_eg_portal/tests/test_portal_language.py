import json

from odoo.tests import HttpCase, new_test_user, tagged


@tagged("post_install", "-at_install")
class TestPortalLanguage(HttpCase):
    """US-16: a customer whose saved language is Arabic who chooses English on
    the portal (the ``frontend_lang`` cookie) sees English: the API answers,
    and the browser gets the translations, in the chosen language, not in
    the saved one."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env["res.lang"]._activate_lang("ar_001")
        cls.customer = new_test_user(
            cls.env, login="re_lang_customer", groups="base.group_portal"
        )
        cls.customer.lang = "ar_001"
        project = cls.env["real.estate.project"].create(
            {"name": "Language Gardens", "code": "LNG"}
        )
        project.with_context(lang="ar_001").name = "حدائق اللغة"
        cls.project = project
        cls.env["real.estate.unit"].create(
            {
                "code": "LNG-0101",
                "project_id": project.id,
                "unit_type": "apartment",
                "bedrooms": 2,
                "area": 120,
                "list_price": 5_000_000,
            }
        )

    def _project_name(self, cookie_lang):
        self.authenticate("re_lang_customer", "re_lang_customer")
        self.opener.cookies.set("frontend_lang", cookie_lang)
        response = self.url_open("/api/v1/projects?limit=100")
        return {p["id"]: p["name"] for p in json.loads(response.content)["data"]}

    def test_us_16_api_answers_in_the_chosen_language(self):
        """The chosen language wins over the language saved on the user."""
        self.assertEqual(
            self._project_name("en_US")[self.project.id], "Language Gardens"
        )
        self.assertEqual(self._project_name("ar_001")[self.project.id], "حدائق اللغة")

    def test_us_16_translations_follow_the_chosen_language(self):
        """The OWL pages ask for their translations without a language."""
        self.authenticate("re_lang_customer", "re_lang_customer")
        self.opener.cookies.set("frontend_lang", "en_US")
        response = self.url_open("/website/translations")
        self.assertEqual(json.loads(response.content)["lang"], "en_US")
        self.opener.cookies.set("frontend_lang", "ar_001")
        response = self.url_open("/website/translations")
        self.assertEqual(json.loads(response.content)["lang"], "ar_001")

    def test_us_16_page_says_its_language(self):
        """<html lang> is the language of the page, so the browser asks for
        that language's translations and caches each one apart."""
        self.authenticate("re_lang_customer", "re_lang_customer")
        self.opener.cookies.set("frontend_lang", "ar_001")
        response = self.url_open("/ar/my/real-estate/units")
        self.assertIn('lang="ar-001"', response.text)
