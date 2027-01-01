from django.contrib.auth import get_user_model
from decimal import Decimal
from rest_framework import status
from rest_framework.test import APITestCase

from apps.catalog.models import Category, Product, ProductVariant
from .models import CartItem

User = get_user_model()


class CartAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="cart@example.com", password="secure-passphrase-456")
        category = Category.objects.create(name="Shoes", slug="shoes")
        product = Product.objects.create(category=category, name="Runner", slug="runner", status=Product.Status.ACTIVE)
        self.variant = ProductVariant.objects.create(product=product, sku="RUNNER-BLK", name="Black", price="25.00", stock=3)
        self.client.force_authenticate(self.user)

    def test_add_and_update_quantity_and_subtotal(self):
        added = self.client.post("/api/cart/items/", {"variant_id": self.variant.pk, "quantity": 2}, format="json")
        self.assertEqual(added.status_code, status.HTTP_201_CREATED)
        updated = self.client.post("/api/cart/items/", {"variant_id": self.variant.pk, "quantity": 3}, format="json")
        self.assertEqual(updated.status_code, status.HTTP_200_OK)
        cart = self.client.get("/api/cart/")
        self.assertEqual(cart.data["subtotal"], Decimal("75.00"))
        self.assertEqual(cart.data["items"][0]["quantity"], 3)

    def test_rejects_quantity_over_stock_without_creating_item(self):
        response = self.client.post("/api/cart/items/", {"variant_id": self.variant.pk, "quantity": 4}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(CartItem.objects.exists())
