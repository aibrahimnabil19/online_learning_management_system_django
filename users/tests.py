from django.test import TestCase
from .models import User

class UserModelTests(TestCase):
    def test_create_user(self):
        user = User.objects.create_user(email="student@example.com", password="password123")
        self.assertEqual(user.email, "student@example.com")
