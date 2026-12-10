from django.test import TestCase

# Create your tests here.

from django.contrib.auth import get_user_model
from django.core.exceptions import BadRequest
from django.test import Client, TestCase, override_settings
from django.urls import path, reverse

from impmotor import urls as real_urls


def _test_400_view(request):
    raise BadRequest("Invalid test request")


def _test_500_view(request):
    raise RuntimeError("Unexpected test error")


class _TestURLConf:
    urlpatterns = list(real_urls.urlpatterns) + [
        path("_test-400/", _test_400_view, name="test_400"),
        path("_test-500/", _test_500_view, name="test_500"),
    ]


User = get_user_model()


@override_settings(
    DEBUG=False,
    ALLOWED_HOSTS=["testserver", "localhost", "127.0.0.1"],
    ROOT_URLCONF=_TestURLConf,
)
class ErrorPagesTests(TestCase):
    def setUp(self):
        self.client = Client(raise_request_exception=False)
        self.customer = User.objects.create_user(
            username="customer_test",
            password="StrongPassword123!",
            is_staff=False,
        )

    def test_404_renders_custom_template(self):
        response = self.client.get("/this-url-does-not-exist/")
        self.assertEqual(response.status_code, 404)
        self.assertTemplateUsed(response, "404.html")

    def test_403_renders_custom_template_for_non_staff_user(self):
        self.client.force_login(self.customer)
        response = self.client.get(reverse("staffconsole:vehicle_list"))
        self.assertEqual(response.status_code, 403)
        self.assertTemplateUsed(response, "403.html")

    def test_400_renders_custom_template(self):
        response = self.client.get("/_test-400/")
        self.assertEqual(response.status_code, 400)
        self.assertTemplateUsed(response, "400.html")

    def test_500_renders_custom_template(self):
        response = self.client.get("/_test-500/")
        self.assertEqual(response.status_code, 500)
        self.assertTemplateUsed(response, "500.html")