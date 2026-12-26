from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Address

User = get_user_model()


class AccountAPITests(APITestCase):
    def test_register_and_login_with_email(self):
        response = self.client.post("/api/auth/register/", {
            "email": "buyer@example.com",
            "first_name": "Buyer",
            "last_name": "Example",
            "password": "secure-passphrase-456",
            "password_confirm": "secure-passphrase-456",
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.get(email="buyer@example.com").check_password("secure-passphrase-456"))

        login = self.client.post("/api/auth/login/", {
            "email": "buyer@example.com", "password": "secure-passphrase-456",
        }, format="json")
        self.assertEqual(login.status_code, status.HTTP_200_OK)
        self.assertIn("access", login.data)
        self.assertIn("refresh", login.data)

    def test_addresses_are_private_to_the_owner(self):
        owner = User.objects.create_user(email="owner@example.com", password="secure-passphrase-456")
        other = User.objects.create_user(email="other@example.com", password="secure-passphrase-456")
        self.client.force_authenticate(owner)
        response = self.client.post("/api/accounts/addresses/", {
            "label": "Home", "phone_number": "+923001234567",
            "street_address": "1 Main Road", "city": "Lahore",
            "postal_code": "54000", "address_type": "shipping", "is_default": True,
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        address = Address.objects.get(user=owner)

        self.client.force_authenticate(other)
        denied = self.client.get(f"/api/accounts/addresses/{address.pk}/")
        self.assertEqual(denied.status_code, status.HTTP_404_NOT_FOUND)
