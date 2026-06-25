from django.test import TestCase
from users.models import User
from courses.models import Category, Course
from .models import Quiz

class AssessmentTests(TestCase):
    def test_quiz_creation(self):
        instructor = User.objects.create_user(email="instructor@example.com", password="password123", role="instructor", is_instructor_approved=True)
        category = Category.objects.create(name="Business")
        course = Course.objects.create(instructor=instructor, category=category, title="Business 101", description="Basics")
        quiz = Quiz.objects.create(course=course, title="Intro Quiz")
        self.assertEqual(quiz.title, "Intro Quiz")
