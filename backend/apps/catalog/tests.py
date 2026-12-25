from decimal import Decimal
from django.contrib.auth import get_user_model
from django.db import IntegrityError
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Category, Product, ProductVariant

User = get_user_model()


class CatalogAPITests(APITestCase):
    def setUp(self):
        # Users
        self.customer = User.objects.create_user(
            # username="customer",
            email="customer@example.com",
            password="strongpassword123",
            is_staff=False,
        )
        self.admin = User.objects.create_superuser(
            # username="admin",
            email="admin@example.com",
            password="strongpassword123",
        )

        # Category
        self.category = Category.objects.create(
            name="T-Shirts",
            slug="t-shirts",
            description="Casual wear",
            is_active=True,
        )

        # Products with different statuses
        self.active_product = Product.objects.create(
            category=self.category,
            name="Active Shirt",
            slug="active-shirt",
            status=Product.Status.ACTIVE,
        )
        self.draft_product = Product.objects.create(
            category=self.category,
            name="Draft Shirt",
            slug="draft-shirt",
            status=Product.Status.DRAFT,
        )
        self.inactive_product = Product.objects.create(
            category=self.category,
            name="Inactive Shirt",
            slug="inactive-shirt",
            status=Product.Status.INACTIVE,
        )

        # URLs
        self.public_list_url = reverse("product-list")
        self.admin_list_url = reverse("admin-products-list")
        self.admin_detail_url = reverse(
            "admin-products-detail", kwargs={"pk": self.active_product.pk}
        )

    def test_public_list_shows_only_active_products(self):
        """Active products appear on GET /api/v1/products/; draft and inactive do not."""
        response = self.client.get(self.public_list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Handle both paginated ("results") and unpaginated responses
        data = response.data.get("results", response.data)
        returned_slugs = [item["slug"] for item in data]

        self.assertIn(self.active_product.slug, returned_slugs)
        self.assertNotIn(self.draft_product.slug, returned_slugs)
        self.assertNotIn(self.inactive_product.slug, returned_slugs)

    def test_duplicate_sku_raises_integrity_error(self):
        """Duplicate SKU raises an IntegrityError at the database level."""
        ProductVariant.objects.create(
            product=self.active_product,
            sku="TSHIRT-BLK-S",
            name="Small / Black",
            price=Decimal("1999.00"),
        )

        with self.assertRaises(IntegrityError):
            ProductVariant.objects.create(
                product=self.active_product,
                sku="TSHIRT-BLK-S",  # Duplicate SKU
                name="Medium / Black",
                price=Decimal("2199.00"),
            )

    def test_anonymous_and_customer_cannot_create_product(self):
        """Anonymous users get 401/403 and regular customers get 403 on POST /api/v1/admin/products/."""
        payload = {
            "category": self.category.pk,
            "name": "Unauthorized Shirt",
            "slug": "unauthorized-shirt",
            "description": "Should not be created",
            "status": Product.Status.ACTIVE,
        }

        # 1. Anonymous user
        anon_response = self.client.post(self.admin_list_url, payload, format="json")
        self.assertIn(
            anon_response.status_code,
            [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN],
        )

        # 2. Regular customer
        self.client.force_authenticate(user=self.customer)
        customer_response = self.client.post(self.admin_list_url, payload, format="json")
        self.assertEqual(customer_response.status_code, status.HTTP_403_FORBIDDEN)

        # Verify nothing was created
        self.assertFalse(Product.objects.filter(slug="unauthorized-shirt").exists())

    def test_admin_can_create_and_update_products(self):
        """Admin users can create (201) and update (200) products."""
        self.client.force_authenticate(user=self.admin)

        # Create (201 Created)
        create_payload = {
            "category": self.category.pk,
            "name": "Admin Created Shirt",
            "slug": "admin-created-shirt",
            "description": "Created by admin",
            "status": Product.Status.DRAFT,
        }
        create_response = self.client.post(
            self.admin_list_url, create_payload, format="json"
        )
        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Product.objects.filter(slug="admin-created-shirt").exists())

        # Update (200 OK)
        update_payload = {"name": "Updated Active Shirt", "status": Product.Status.ACTIVE}
        update_response = self.client.patch(
            self.admin_detail_url, update_payload, format="json"
        )
        self.assertEqual(update_response.status_code, status.HTTP_200_OK)

        self.active_product.refresh_from_db()
        self.assertEqual(self.active_product.name, "Updated Active Shirt")