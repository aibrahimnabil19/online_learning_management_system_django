from rest_framework import serializers
from users.models import User, InstructorProfile
from .models import Category, Course, Lesson, Enrollment, Progress, Favorite

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "slug", "description")
        read_only_fields = ("slug",)

class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ("id", "course", "title", "content", "lesson_type", "video", "attachment", "order", "is_preview", "created_at")
        read_only_fields = ("created_at",)

class CourseSerializer(serializers.ModelSerializer):
    instructor_email = serializers.EmailField(source="instructor.email", read_only=True)
    category_name = serializers.CharField(source="category.name", read_only=True)
    lessons = LessonSerializer(many=True, read_only=True)
    enrolled_count = serializers.IntegerField(source="enrollments.count", read_only=True)
    average_progress = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = (
            "id", "instructor", "instructor_email", "category", "category_name",
            "title", "slug", "description", "thumbnail", "level", "price",
            "is_published", "is_archived", "created_at", "updated_at",
            "lessons", "enrolled_count", "average_progress",
        )
        read_only_fields = ("slug", "created_at", "updated_at", "enrolled_count", "average_progress")

    def get_average_progress(self, obj):
        records = obj.progress_records.all()
        if not records.exists():
            return 0
        return round(sum(p.percentage for p in records) / records.count(), 2)

class EnrollmentSerializer(serializers.ModelSerializer):
    student_email = serializers.EmailField(source="student.email", read_only=True)
    course_title = serializers.CharField(source="course.title", read_only=True)

    class Meta:
        model = Enrollment
        fields = ("id", "student", "student_email", "course", "course_title", "enrolled_at", "completed", "completed_at")
        read_only_fields = ("enrolled_at", "completed_at")

class ProgressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Progress
        fields = ("id", "student", "course", "lesson", "completed", "completed_at", "percentage")
        read_only_fields = ("completed_at",)

class FavoriteSerializer(serializers.ModelSerializer):
    course_title = serializers.CharField(source="course.title", read_only=True)

    class Meta:
        model = Favorite
        fields = ("id", "user", "course", "course_title", "created_at")
        read_only_fields = ("created_at",)
