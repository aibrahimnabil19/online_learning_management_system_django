from django.test import TestCase
from users.models import User
from .models import Notification

class CommunicationTests(TestCase):
    def test_notification_creation(self):
        user = User.objects.create_user(email="user@example.com", password="password123")
        n = Notification.objects.create(user=user, title="Welcome", message="Hello")
        self.assertEqual(n.title, "Welcome")
