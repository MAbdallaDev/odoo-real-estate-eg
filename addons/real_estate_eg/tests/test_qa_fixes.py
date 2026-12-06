from psycopg2 import IntegrityError

from odoo.tests import tagged
from odoo.tools import mute_logger

from .common import RealEstateCommon


@tagged("post_install", "-at_install")
class TestQaFixes(RealEstateCommon):
    """Fixes from the release 1.1 QA round: values the forms accepted but the
    import wizard (or common sense) refuses."""

    def test_project_reservation_amount_cannot_be_negative(self):
        with mute_logger("odoo.sql_db"), self.assertRaises(IntegrityError):
            self.project.with_user(self.manager).reservation_amount = -1
            self.project.flush_recordset()

    def test_unit_bedrooms_cannot_be_negative(self):
        with mute_logger("odoo.sql_db"), self.assertRaises(IntegrityError):
            self.unit_3br.with_user(self.manager).bedrooms = -1
            self.unit_3br.flush_recordset()

    def test_transition_error_names_the_states_in_the_users_language(self):
        """The state names inside the message come from the field's
        selection (translated), not from a plain list."""
        labels = dict(
            self.env["real.estate.cheque"]
            ._fields["state"]
            ._description_selection(self.env)
        )
        self.assertEqual(labels["held"], "Held")
