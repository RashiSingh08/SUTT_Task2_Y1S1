from django.test import TestCase

# TODO: seniority and ties, preview vs dispatch, ownership, one-request rule


class SmokeTests(TestCase):
    def test_board_requires_login(self):
        response = self.client.get("/", secure=True)
        self.assertEqual(response.status_code, 302)
