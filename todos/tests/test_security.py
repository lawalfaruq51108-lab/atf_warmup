from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from todos.models import TodoList

User = get_user_model()
PASSWORD = "Str0ngPass!23"


class SecurityTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="a@example.com", password=PASSWORD)
        self.client.force_login(self.user)

    def test_user_text_is_escaped_not_executed(self):
        payload = "<script>alert(1)</script>"
        self.client.post(reverse("todos:list-create"), {"name": payload})
        response = self.client.get(reverse("todos:index"))
        self.assertContains(response, "&lt;script&gt;alert(1)&lt;/script&gt;")
        self.assertNotContains(response, payload)

    @override_settings(SESSION_COOKIE_SECURE=True, CSRF_COOKIE_SECURE=True)
    def test_auth_cookies_are_secure_and_httponly(self):
        anon = self.client.__class__()
        response = anon.post(
            reverse("signup"),
            {
                "email": "fresh@example.com",
                "password1": PASSWORD,
                "password2": PASSWORD,
            },
        )
        session = response.cookies.get("sessionid")
        self.assertIsNotNone(session)
        self.assertTrue(session["secure"])
        self.assertTrue(session["httponly"])

        fresh = self.client.__class__()
        csrf_page = fresh.get(reverse("login"))
        csrf_cookie = csrf_page.cookies.get("csrftoken")
        self.assertIsNotNone(csrf_cookie)
        self.assertTrue(csrf_cookie["secure"])

    @override_settings(SECURE_SSL_REDIRECT=True)
    def test_http_redirects_to_https(self):
        response = self.client.get("/healthz", secure=False)
        self.assertEqual(response.status_code, 301)
        self.assertTrue(response.url.startswith("https://"))

    @override_settings(DEBUG=False)
    def test_missing_page_is_plain_404(self):
        response = self.client.get("/definitely-not-a-route/")
        self.assertEqual(response.status_code, 404)
        self.assertNotIn("Request Method:", response.content.decode())

    def test_unknown_format_still_404(self):
        response = self.client.get("/lists/not-a-uuid/")
        self.assertEqual(response.status_code, 404)

    def test_no_csrf_exempt_or_unsafe_filters_in_source(self):
        import pathlib

        root = pathlib.Path(__file__).resolve().parents[2]
        for path in root.rglob("*.py"):
            if "tests" in path.parts or "migrations" in path.parts:
                continue
            source = path.read_text(encoding="utf-8")
            self.assertNotIn("csrf_exempt", source, path.name)
            self.assertNotIn("mark_safe", source, path.name)
