from rest_framework import serializers
from .models import Quiz, QuizQuestion, QuizAttempt, Assignment, Submission, QuizSubmissionAnswer

class QuizQuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuizQuestion
        fields = ("id", "quiz", "prompt", "option_a", "option_b", "option_c", "option_d", "correct_option")

class QuizSerializer(serializers.ModelSerializer):
    questions = QuizQuestionSerializer(many=True, read_only=True)

    class Meta:
        model = Quiz
        fields = ("id", "course", "title", "description", "passing_score", "time_limit_minutes", "created_at", "questions")

class QuizAttemptSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuizAttempt
        fields = ("id", "quiz", "student", "score", "submitted_at")
        read_only_fields = ("student", "score", "submitted_at")

class QuizSubmissionAnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuizSubmissionAnswer
        fields = ("id", "attempt", "question", "selected_option", "is_correct")
        read_only_fields = ("is_correct",)

class AssignmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Assignment
        fields = ("id", "course", "title", "description", "due_date", "attachment", "created_at")
        read_only_fields = ("created_at",)

class SubmissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Submission
        fields = ("id", "assignment", "student", "answer_text", "file_upload", "score", "feedback", "submitted_at")
        read_only_fields = ("student", "score", "feedback", "submitted_at")
