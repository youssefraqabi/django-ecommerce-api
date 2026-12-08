from unittest.mock import patch

from django.db import DatabaseError
from django.test import TestCase
from django.urls import reverse


class HealthCheckTests(TestCase):

    def test_health_check_success(self):
        response = self.client.get(
            reverse("health-check")
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"status": "healthy"},
        )

    @patch("config.views.connection.cursor")
    def test_health_check_database_unavailable(
        self, mock_cursor
    ):
        mock_cursor.side_effect = DatabaseError(
            "Database unavailable"
        )

        response = self.client.get(
            reverse("health-check")
        )

        self.assertEqual(response.status_code, 503)
        self.assertEqual(
            response.json(),
            {"status": "unhealthy"},
        )

    def test_health_check_rejects_post(self):
        response = self.client.post(
            reverse("health-check")
        )

        self.assertEqual(response.status_code, 405)

