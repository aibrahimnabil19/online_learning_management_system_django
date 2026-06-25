from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import QuizViewSet, QuizQuestionViewSet, AssignmentViewSet, SubmissionViewSet

router = DefaultRouter()
router.register(r"quizzes", QuizViewSet, basename="quizzes")
router.register(r"quiz-questions", QuizQuestionViewSet, basename="quiz-questions")
router.register(r"assignments", AssignmentViewSet, basename="assignments")
router.register(r"submissions", SubmissionViewSet, basename="submissions")

urlpatterns = [path("", include(router.urls))]
