from django.test import TestCase
from users.models import User
from .models import Category, Course

class CourseTests(TestCase):
    def test_course_slug_generated(self):
        instructor = User.objects.create_user(email="instructor@example.com", password="password123", role="instructor", is_instructor_approved=True)
        category = Category.objects.create(name="Programming")
        course = Course.objects.create(instructor=instructor, category=category, title="Django Basics", description="Learn Django")
        self.assertTrue(course.slug)
