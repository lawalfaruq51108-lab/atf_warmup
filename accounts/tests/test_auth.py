from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from todos.models import TodoList

User = get_user_model()
GOOD_PASSWORD = "Str0ngPass!23"


class SignupTests(TestCase):
    def test_signup_creates_hashed_user_and_logs_in(self):
        response = self.client.post(
            reverse("signup"),
            {
                "email": "new@example.com",
                "password1": GOOD_PASSWORD,
                "password2": GOOD_PASSWORD,
            },
        )
        self.assertRedirects(response, reverse("todos:index"))
        user = User.objects.get(email="new@example.com")
        self.assertTrue(user.password.startswith("pbkdf2_"))
        self.assertNotEqual(user.password, GOOD_PASSWORD)
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_duplicate_email_is_case_insensitive(self):
        User.objects.create_user(email="dup@example.com", password=GOOD_PASSWORD)
        response = self.client.post(
            reverse("signup"),
            {
                "email": "DUP@Example.COM",
                "password1": GOOD_PASSWORD,
                "password2": GOOD_PASSWORD,
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "already exists")
        self.assertEqual(User.objects.filter(email__iexact="dup@example.com").count(), 1)

    def test_short_password_rejected(self):
        response = self.client.post(
            reverse("signup"),
            {
                "email": "short@example.com",
                "password1": "abc",
                "password2": "abc",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(email="short@example.com").exists())

    def test_empty_fields_rejected(self):
        response = self.client.post(
            reverse("signup"), {"email": "", "password1": "", "password2": ""}
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.exists())

    def test_invalid_email_rejected(self):
        response = self.client.post(
            reverse("signup"),
            {
                "email": "not-an-email",
                "password1": GOOD_PASSWORD,
                "password2": GOOD_PASSWORD,
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.exists())


class LoginTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="login@example.com", password=GOOD_PASSWORD
        )

    def test_login_success(self):
        response = self.client.post(
            reverse("login"),
            {"username": "login@example.com", "password": GOOD_PASSWORD},
        )
        self.assertRedirects(response, reverse("todos:index"))

    def test_login_email_is_case_insensitive(self):
        response = self.client.post(
            reverse("login"),
            {"username": "LOGIN@EXAMPLE.COM", "password": GOOD_PASSWORD},
        )
        self.assertEqual(response.status_code, 302)

    def test_wrong_password_is_generic(self):
        response = self.client.post(
            reverse("login"),
            {"username": "login@example.com", "password": "WrongPass!23"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Incorrect email or password.")
        self.assertNotContains(response, "WrongPass")

    def test_unknown_email_is_same_generic_error(self):
        response = self.client.post(
            reverse("login"),
            {"username": "nobody@example.com", "password": "WrongPass!23"},
        )
        self.assertContains(response, "Incorrect email or password.")

    def test_empty_login_fields(self):
        response = self.client.post(reverse("login"), {"username": "", "password": ""})
        self.assertContains(response, "Please enter your email.")
        self.assertContains(response, "Please enter your password.")

    def test_post_logout_clears_session(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("logout"))
        self.assertRedirects(response, reverse("login"))
        followup = self.client.get(reverse("todos:index"))
        self.assertEqual(followup.status_code, 302)
        self.assertTrue(followup.url.startswith("/login/"))

    def test_get_logout_is_not_allowed(self):
        self.assertEqual(self.client.get(reverse("logout")).status_code, 405)


class SignedOutAccessTests(TestCase):
    def test_public_pages_and_healthz_are_reachable(self):
        self.assertEqual(self.client.get(reverse("login")).status_code, 200)
        self.assertEqual(self.client.get(reverse("signup")).status_code, 200)
        self.assertEqual(self.client.get("/healthz").status_code, 200)
        self.assertEqual(self.client.get("/healthz").content, b"ok")

    def test_protected_urls_redirect_signed_out_visitors(self):
        user = User.objects.create_user(email="x@example.com", password=GOOD_PASSWORD)
        todo_list = TodoList.objects.create(owner=user, name="secret list")
        urls = [
            "/",
            reverse("todos:index"),
            reverse("todos:list-detail", args=[todo_list.pk]),
            reverse("todos:list-delete", args=[todo_list.pk]),
        ]
        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 302)
                self.assertTrue(response.url.startswith("/login/"))
                self.assertNotIn("secret list", response.content.decode())

    def test_signed_in_users_are_redirected_away_from_login_and_signup(self):
        user = User.objects.create_user(email="y@example.com", password=GOOD_PASSWORD)
        self.client.force_login(user)
        self.assertRedirects(
            self.client.get(reverse("login")), reverse("todos:index")
        )
        self.assertRedirects(
            self.client.get(reverse("signup")), reverse("todos:index")
        )
