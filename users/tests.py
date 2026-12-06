from django.contrib.auth import get_user_model
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase
from django.db import IntegrityError, transaction
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest.mock import patch

from django.db import close_old_connections, connections
from rest_framework.test import APIClient, APITransactionTestCase

from .serializers import RegisterSerializer


User = get_user_model()


class AuthenticationAPITests(APITestCase):

    def setUp(self):
        self.register_url = reverse("user-register")
        self.login_url = reverse("token_obtain_pair")
        self.refresh_url = reverse("token_refresh")
        self.profile_url = reverse("user-profile")

        self.password = "TestPassword123!Secure"

        self.user = User.objects.create_user(
            username="existingcustomer",
            email="existing@example.com",
            password=self.password,
        )
    def registration_data(self, **overrides):
        data = {
            "username": "newcustomer",
            "email": "new@example.com",
            "password": "StrongPassword456!Test",
            "password2": "StrongPassword456!Test",
        }

        data.update(overrides)
        return data

    def test_valid_registration(self):
        data = {
            "username": "newcustomer",
            "email": "new@example.com",
            "password": "StrongPassword456!Test",
            "password2": "StrongPassword456!Test",
        }

        response = self.client.post(
            self.register_url,
            data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )
        self.assertTrue(
            User.objects.filter(username="newcustomer").exists()
        )
        self.assertNotIn("password", response.data)
        self.assertNotIn("password2", response.data)

        new_user = User.objects.get(username="newcustomer")
        self.assertTrue(
            new_user.check_password("StrongPassword456!Test")
        )

    def test_password_mismatch(self):
        data = {
            "username": "newcustomer",
            "email": "new@example.com",
            "password": "StrongPassword456!Test",
            "password2": "DifferentPassword456!Test",
        }

        response = self.client.post(
            self.register_url,
            data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertEqual(User.objects.count(), 1)

    def test_duplicate_username(self):
        data = {
            "username": "existingcustomer",
            "email": "another@example.com",
            "password": "StrongPassword456!Test",
            "password2": "StrongPassword456!Test",
        }

        response = self.client.post(
            self.register_url,
            data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertIn("username", response.data)

    def test_duplicate_email(self):
        data = {
            "username": "anothercustomer",
            "email": "existing@example.com",
            "password": "StrongPassword456!Test",
            "password2": "StrongPassword456!Test",
        }

        response = self.client.post(
            self.register_url,
            data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertIn("email", response.data)

    def test_weak_password(self):
        data = {
            "username": "newcustomer",
            "email": "new@example.com",
            "password": "12345678",
            "password2": "12345678",
        }

        response = self.client.post(
            self.register_url,
            data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertEqual(User.objects.count(), 1)

    def test_valid_jwt_login(self):
        response = self.client.post(
            self.login_url,
            {
                "username": "existingcustomer",
                "password": self.password,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_invalid_jwt_login(self):
        response = self.client.post(
            self.login_url,
            {
                "username": "existingcustomer",
                "password": "WrongPassword123!",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_refresh_token(self):
        login_response = self.client.post(
            self.login_url,
            {
                "username": "existingcustomer",
                "password": self.password,
            },
            format="json",
        )

        self.assertEqual(
            login_response.status_code,
            status.HTTP_200_OK,
        )

        refresh_token = login_response.data["refresh"]

        response = self.client.post(
            self.refresh_url,
            {"refresh": refresh_token},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )
        self.assertIn("access", response.data)

    def test_profile_requires_authentication(self):
        response = self.client.get(self.profile_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_authenticated_user_profile(self):
        login_response = self.client.post(
            self.login_url,
            {
                "username": "existingcustomer",
                "password": self.password,
            },
            format="json",
        )

        self.assertEqual(
            login_response.status_code,
            status.HTTP_200_OK,
        )

        access_token = login_response.data["access"]

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {access_token}"
        )

        response = self.client.get(self.profile_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            response.data["username"],
            "existingcustomer",
        )
        self.assertEqual(
            response.data["email"],
            "existing@example.com",
        )
        self.assertNotIn("password", response.data)
        
    #missing email field test
    def test_registration_requires_email(self):
        data = self.registration_data()
        data.pop("email")

        response = self.client.post(
            self.register_url,
            data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertIn("email", response.data)
        self.assertEqual(User.objects.count(), 1)
        
        #Test 2 — Blank email
    def test_registration_rejects_blank_email(self):
        data = self.registration_data(email="")

        response = self.client.post(
            self.register_url,
            data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertIn("email", response.data)
        self.assertEqual(User.objects.count(), 1)
        
    #Test 3 — Invalid email format
    def test_registration_rejects_invalid_email(self):
        data = self.registration_data(
            email="invalid-email"
        )

        response = self.client.post(
            self.register_url,
            data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertIn("email", response.data)
        self.assertEqual(User.objects.count(), 1)
        
    #Test 4 — Case-insensitive duplicate email
    def test_registration_rejects_duplicate_email_case(self):
        data = self.registration_data(
            email="EXISTING@EXAMPLE.COM"
        )

        response = self.client.post(
            self.register_url,
            data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertIn("email", response.data)
        self.assertEqual(User.objects.count(), 1)
        
    #Test 5 — Email normalization
    def test_registration_normalizes_email(self):
        data = self.registration_data(
            email="NewCustomer@Example.COM"
        )

        response = self.client.post(
            self.register_url,
            data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        new_user = User.objects.get(
            username="newcustomer"
        )

        self.assertEqual(
            new_user.email,
            "newcustomer@example.com",
        )

        self.assertEqual(
            response.data["email"],
            "newcustomer@example.com",
        )

        self.assertEqual(User.objects.count(), 2)
        
    #Test 1 — Password similar to username
    def test_registration_rejects_password_similar_to_username(self):
        data = self.registration_data(
            username="wirelesscustomer",
            password="wirelesscustomer!",
            password2="wirelesscustomer!",
        )

        response = self.client.post(
            self.register_url,
            data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertIn("password", response.data)
        self.assertEqual(User.objects.count(), 1)
        
    #Test 2 — Password similar to email
    def test_registration_rejects_password_similar_to_email(self):
        data = self.registration_data(
            email="electronicsbuyer@example.com",
            password="electronicsbuyer!",
            password2="electronicsbuyer!",
        )

        response = self.client.post(
            self.register_url,
            data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertIn("password", response.data)
        self.assertEqual(User.objects.count(), 1)
        
    #Test 3 — Strong, unrelated password
    def test_registration_accepts_unrelated_password(self):
        data = self.registration_data(
            password="K9!vR4#pL8@mT2",
            password2="K9!vR4#pL8@mT2",
        )

        response = self.client.post(
            self.register_url,
            data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        new_user = User.objects.get(
            username="newcustomer"
        )

        self.assertTrue(
            new_user.check_password(data["password"])
        )

        self.assertNotIn("password", response.data)
        self.assertNotIn("password2", response.data)
        self.assertEqual(User.objects.count(), 2)
        
        #Test 1 — Duplicate email  
    def test_database_rejects_duplicate_email(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                User.objects.create_user(
                    username="duplicatecustomer",
                    email="existing@example.com",
                    password=self.password,
                )

        self.assertEqual(User.objects.count(), 1)
        
    #Test 2 — Case-insensitive duplicate email
    def test_database_rejects_duplicate_email_case(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                User.objects.create_user(
                    username="duplicatecustomer",
                    email="EXISTING@EXAMPLE.COM",
                    password=self.password,
                )

        self.assertEqual(User.objects.count(), 1)
    
    #Test 3 — Different email
    def test_database_accepts_unique_email(self):
        user = User.objects.create_user(
            username="anothercustomer",
            email="another@example.com",
            password=self.password,
        )

        self.assertIsNotNone(user.pk)
        self.assertEqual(User.objects.count(), 2)
        
    #Test 4 — Multiple blank emails
    def test_database_allows_multiple_blank_emails(self):
        User.objects.create_user(
            username="blankcustomer1",
            email="",
            password=self.password,
        )

        User.objects.create_user(
            username="blankcustomer2",
            email="",
            password=self.password,
        )

        self.assertEqual(
            User.objects.filter(email="").count(),
            2,
        )

        self.assertEqual(User.objects.count(), 3)
        
class RegistrationConcurrencyTests(APITransactionTestCase):

    def setUp(self):
        self.register_url = reverse("user-register")

    def test_concurrent_registration_same_email(self):
        barrier = Barrier(2)

        original_create = RegisterSerializer.create

        def synchronized_create(serializer, validated_data):
            barrier.wait(timeout=15)

            return original_create(
                serializer,
                validated_data,
            )

        def register(username, email):
            close_old_connections()

            try:
                client = APIClient()

                response = client.post(
                    self.register_url,
                    {
                        "username": username,
                        "email": email,
                        "password": "StrongPassword456!Test",
                        "password2": "StrongPassword456!Test",
                    },
                    format="json",
                )

                return response.status_code, response.data

            finally:
                connections.close_all()

        with patch.object(
            RegisterSerializer,
            "create",
            synchronized_create,
        ):
            with ThreadPoolExecutor(max_workers=2) as executor:
                first = executor.submit(
                    register,
                    "customer1",
                    "buyer@example.com",
                )

                second = executor.submit(
                    register,
                    "customer2",
                    "BUYER@EXAMPLE.COM",
                )

                results = [
                    first.result(timeout=30),
                    second.result(timeout=30),
                ]

        status_codes = sorted(
            code for code, _ in results
        )

        self.assertEqual(
            status_codes,
            [
                status.HTTP_201_CREATED,
                status.HTTP_400_BAD_REQUEST,
            ],
        )

        for code, data in results:
            if code == status.HTTP_400_BAD_REQUEST:
                self.assertIn("email", data)

                self.assertEqual(
                    str(data["email"][0]),
                    "This email is already registered.",
                )

        self.assertEqual(
            User.objects.filter(
                email__iexact="buyer@example.com"
            ).count(),
            1,
        )

        self.assertEqual(User.objects.count(), 1)