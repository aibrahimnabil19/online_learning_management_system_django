from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from django.utils import timezone
from courses.models import Course
from users.models import User
from users.permissions import IsAdminRole, IsApprovedInstructor
from .models import Quiz, QuizQuestion, QuizAttempt, Assignment, Submission, QuizSubmissionAnswer
from .serializers import QuizSerializer, QuizQuestionSerializer, QuizAttemptSerializer, AssignmentSerializer, SubmissionSerializer, QuizSubmissionAnswerSerializer

class QuizViewSet(viewsets.ModelViewSet):
    queryset = Quiz.objects.select_related("course").prefetch_related("questions").all()
    serializer_class = QuizSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_staff or getattr(user, "role", None) == "admin":
            return self.queryset
        return self.queryset.filter(course__is_published=True)

    def perform_create(self, serializer):
        course = serializer.validated_data["course"]
        if course.instructor != self.request.user and not self.request.user.is_staff and self.request.user.role != "admin":
            raise PermissionDenied("Only the course owner can create quizzes.")
        serializer.save()

    @action(detail=True, methods=["post"])
    def submit(self, request, pk=None):
        quiz = self.get_object()
        answers = request.data.get("answers", [])
        total = quiz.questions.count() or 1
        correct = 0
        attempt = QuizAttempt.objects.create(quiz=quiz, student=request.user, score=0)
        for answer in answers:
            question = quiz.questions.get(id=answer["question"])
            selected = answer["selected_option"].upper()
            is_correct = selected == question.correct_option
            if is_correct:
                correct += 1
            QuizSubmissionAnswer.objects.create(
                attempt=attempt,
                question=question,
                selected_option=selected,
                is_correct=is_correct,
            )
        score = round((correct / total) * 100, 2)
        attempt.score = score
        attempt.save(update_fields=["score"])
        return Response({"quiz": quiz.id, "score": score, "passed": score >= quiz.passing_score})

class QuizQuestionViewSet(viewsets.ModelViewSet):
    queryset = QuizQuestion.objects.select_related("quiz").all()
    serializer_class = QuizQuestionSerializer

    def perform_create(self, serializer):
        quiz = serializer.validated_data["quiz"]
        if quiz.course.instructor != self.request.user and not self.request.user.is_staff and self.request.user.role != "admin":
            raise PermissionDenied("Only the course owner can add questions.")
        serializer.save()

class AssignmentViewSet(viewsets.ModelViewSet):
    queryset = Assignment.objects.select_related("course").all()
    serializer_class = AssignmentSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_staff or getattr(user, "role", None) == "admin":
            return self.queryset
        return self.queryset.filter(course__is_published=True)

    def perform_create(self, serializer):
        course = serializer.validated_data["course"]
        if course.instructor != self.request.user and not self.request.user.is_staff and self.request.user.role != "admin":
            raise PermissionDenied("Only the course owner can create assignments.")
        serializer.save()

class SubmissionViewSet(viewsets.ModelViewSet):
    queryset = Submission.objects.select_related("assignment", "student").all()
    serializer_class = SubmissionSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_staff or getattr(user, "role", None) == "admin":
            return self.queryset
        if getattr(user, "role", None) == "instructor":
            return self.queryset.filter(assignment__course__instructor=user)
        return self.queryset.filter(student=user)

    def perform_create(self, serializer):
        assignment = serializer.validated_data["assignment"]
        serializer.save(student=self.request.user)

    @action(detail=True, methods=["patch"])
    def grade(self, request, pk=None):
        submission = self.get_object()
        if submission.assignment.course.instructor != request.user and not request.user.is_staff and request.user.role != "admin":
            return Response({"detail": "Not allowed."}, status=status.HTTP_403_FORBIDDEN)
        submission.score = request.data.get("score", submission.score)
        submission.feedback = request.data.get("feedback", submission.feedback)
        submission.save(update_fields=["score", "feedback"])
        return Response(SubmissionSerializer(submission).data)
