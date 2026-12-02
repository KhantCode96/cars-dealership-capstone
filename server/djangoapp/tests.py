from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import Client, TestCase


class DealershipTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_cars", verbosity=0)
        User.objects.create_user(username="test-reviewer", password="test-only-example!")

    def test_public_evidence_endpoints(self):
        self.assertEqual(self.client.get("/fetchDealers").status_code, 200)
        kansas = self.client.get("/fetchDealers/Kansas").json()["dealers"]
        self.assertTrue(kansas)
        self.assertTrue(all(dealer["state"] == "Kansas" for dealer in kansas))
        self.assertEqual(self.client.get("/fetchDealer/1").json()["dealer"]["id"], 1)
        self.assertTrue(self.client.get("/fetchReviews/dealer/15").json()["reviews"])
        self.assertTrue(self.client.get("/djangoapp/get_cars").json()["CarModels"])
        self.assertEqual(self.client.get("/analyze/Fantastic%20services").json(), {"sentiment": "positive"})

    def test_login_and_review_require_session_and_csrf(self):
        browser = Client(enforce_csrf_checks=True)
        browser.get("/djangoapp/session")
        credentials = {"userName": "test-reviewer", "password": "test-only-example!"}
        self.assertEqual(browser.post("/djangoapp/login", credentials, content_type="application/json").status_code, 403)
        csrf = browser.cookies["csrftoken"].value
        self.assertEqual(browser.post("/djangoapp/login", credentials, content_type="application/json", HTTP_X_CSRFTOKEN=csrf).status_code, 200)
        csrf = browser.cookies["csrftoken"].value
        review = {"dealership": 15, "review": "Fantastic services", "purchase": False}
        self.assertEqual(browser.post("/djangoapp/add_review", review, content_type="application/json", HTTP_X_CSRFTOKEN=csrf).status_code, 201)
        latest = browser.get("/fetchReviews/dealer/15").json()["reviews"][0]
        self.assertEqual((latest["name"], latest["sentiment"]), ("test-reviewer", "positive"))
        self.assertEqual(browser.post("/djangoapp/logout", {}, content_type="application/json", HTTP_X_CSRFTOKEN=csrf).status_code, 200)
        self.assertEqual(browser.post("/djangoapp/add_review", review, content_type="application/json", HTTP_X_CSRFTOKEN=csrf).status_code, 401)

    def test_registration_and_pages(self):
        data = {"userName": "new-reviewer", "firstName": "Demo", "lastName": "Reviewer",
                "email": "demo@example.org", "password": "testing-example-409!"}
        self.assertEqual(self.client.post("/djangoapp/register", data, content_type="application/json").status_code, 201)
        self.assertEqual(self.client.get("/djangoapp/session").json()["userName"], "new-reviewer")
        self.assertContains(self.client.get("/about/"), "Maya Chen")
        self.assertContains(self.client.get("/contact/"), 'aria-current="page">Contact Us')
        self.assertContains(self.client.get("/dealers/Kansas"), 'id="root"')
