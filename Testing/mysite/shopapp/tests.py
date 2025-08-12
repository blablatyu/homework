from django.contrib.auth.models import Permission, User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from shopapp.models import Order, Product


class OrderDetailViewTestCase(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.user = User.objects.create_user(username="testuser", password="testpass")
        permission = Permission.objects.get(codename="view_order")
        cls.user.user_permissions.add(permission)

    @classmethod
    def tearDownClass(cls):
        cls.user.delete()
        super().tearDownClass()

    def setUp(self):
        self.client.login(username="testuser", password="testpass")
        self.product = Product.objects.create(name="Product 1", price=100)
        self.order = Order.objects.create(
            user=self.user,
            delivery_address="Test address",
            promocode="PROMO123"
        )
        self.order.products.add(self.product)

    def tearDown(self):
        self.order.delete()
        self.product.delete()

    def test_order_details(self):
        url = reverse("shopapp:order_details", kwargs={"pk": self.order.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.order.delivery_address)
        self.assertContains(response, self.order.promocode)
        self.assertEqual(response.context["object"].pk, self.order.pk)


class OrdersExportViewTestCase(TestCase):
    fixtures = ["shopapp/fixtures/users.json", "shopapp/fixtures/products.json", "shopapp/fixtures/orders.json"]

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.staff_user = User.objects.create_user(username="admin", password="adminpass", is_staff=True)

    @classmethod
    def tearDownClass(cls):
        cls.staff_user.delete()
        super().tearDownClass()

    def setUp(self):
        self.client.login(username="admin", password="adminpass")

    def test_orders_export_view(self):
        url = reverse("shopapp:orders_export")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("orders", data)
        self.assertTrue(all("id" in order and "address" in order and "promocode" in order and
                            "user_id" in order and "products" in order
                            for order in data["orders"]))