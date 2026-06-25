from django.db.models import Q
from django.utils import timezone
from rest_framework import viewsets, mixins, generics, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from drf_spectacular.utils import extend_schema
from users.permissions import IsAdminRole, IsApprovedInstructor, IsInstructorRole
from users.models import User, InstructorProfile
from .models import Category, Course, Lesson, Enrollment, Progress, Favorite
from .serializers import CategorySerializer, CourseSerializer, LessonSerializer, EnrollmentSerializer, ProgressSerializer, FavoriteSerializer
from .permissions import IsCourseInstructorOrAdmin, CanManageCourseContent, IsEnrolledOrInstructor

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminRole | permissions.IsAuthenticated]
    search_fields = ["name"]

    def get_permissions(self):
        if self.action in ["list", "retrieve"]:
            return [permissions.IsAuthenticated()]
        return [IsAdminRole()]

class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.select_related("instructor", "category").prefetch_related("lessons", "enrollments", "progress_records").all()
    serializer_class = CourseSerializer
    search_fields = ["title", "description"]
    ordering_fields = ["created_at", "price", "title"]
    filterset_fields = ["category", "level", "is_published", "is_archived"]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.is_staff or getattr(user, "role", None) == "admin":
            return qs
        if getattr(user, "role", None) == "instructor":
            return qs.filter(Q(is_published=True) | Q(instructor=user))
        return qs.filter(is_published=True)

    def perform_create(self, serializer):
        user = self.request.user
        if user.role == User.Role.INSTRUCTOR:
            if not user.is_instructor_approved:
                raise PermissionDenied("Only approved instructors can create courses.")
        elif not user.is_staff:
            raise PermissionDenied("Only instructors or admins can create courses.")
        serializer.save(instructor=user)

    def perform_update(self, serializer):
        course = self.get_object()
        if not (self.request.user.is_staff or self.request.user.role == "admin" or course.instructor == self.request.user):
            raise PermissionDenied("You do not own this course.")
        serializer.save()

    def perform_destroy(self, instance):
        if not (self.request.user.is_staff or self.request.user.role == "admin" or instance.instructor == self.request.user):
            raise PermissionDenied("You do not own this course.")
        instance.delete()

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def publish(self, request, pk=None):
        course = self.get_object()
        if course.instructor != request.user and not request.user.is_staff and request.user.role != "admin":
            return Response({"detail": "Not allowed."}, status=status.HTTP_403_FORBIDDEN)
        course.is_published = True
        course.save(update_fields=["is_published"])
        return Response({"detail": "Course published."})

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def draft(self, request, pk=None):
        course = self.get_object()
        if course.instructor != request.user and not request.user.is_staff and request.user.role != "admin":
            return Response({"detail": "Not allowed."}, status=status.HTTP_403_FORBIDDEN)
        course.is_published = False
        course.save(update_fields=["is_published"])
        return Response({"detail": "Course set to draft."})

    @action(detail=False, methods=["get"], permission_classes=[permissions.IsAuthenticated])
    def mine(self, request):
        qs = self.get_queryset().filter(instructor=request.user)
        return Response(self.get_serializer(qs, many=True).data)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def favorite_toggle(self, request, pk=None):
        course = self.get_object()
        fav, created = Favorite.objects.get_or_create(user=request.user, course=course)
        if not created:
            fav.delete()
            return Response({"detail": "Removed from favorites."})
        return Response({"detail": "Added to favorites."})

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def enroll(self, request, pk=None):
        course = self.get_object()
        enrollment, created = Enrollment.objects.get_or_create(student=request.user, course=course)
        if not created:
            return Response({"detail": "Already enrolled."}, status=status.HTTP_400_BAD_REQUEST)
        return Response(EnrollmentSerializer(enrollment).data, status=status.HTTP_201_CREATED)

class LessonViewSet(viewsets.ModelViewSet):
    queryset = Lesson.objects.select_related("course", "course__instructor").all()
    serializer_class = LessonSerializer
    filterset_fields = ["course", "lesson_type", "is_preview"]
    ordering_fields = ["order", "created_at"]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.is_staff or getattr(user, "role", None) == "admin":
            return qs
        return qs.filter(Q(course__is_published=True) | Q(course__instructor=user))

    def perform_create(self, serializer):
        course = serializer.validated_data["course"]
        if course.instructor != self.request.user and not self.request.user.is_staff and self.request.user.role != "admin":
            raise PermissionDenied("Only the course owner can add lessons.")
        if self.request.user.role == "instructor" and not self.request.user.is_instructor_approved:
            raise PermissionDenied("Approved instructors only.")
        serializer.save()

    def perform_update(self, serializer):
        lesson = self.get_object()
        if lesson.course.instructor != self.request.user and not self.request.user.is_staff and self.request.user.role != "admin":
            raise PermissionDenied("Only the course owner can update lessons.")
        serializer.save()

    def perform_destroy(self, instance):
        if instance.course.instructor != self.request.user and not self.request.user.is_staff and self.request.user.role != "admin":
            raise PermissionDenied("Only the course owner can delete lessons.")
        instance.delete()

class EnrollmentViewSet(viewsets.ModelViewSet):
    queryset = Enrollment.objects.select_related("student", "course").all()
    serializer_class = EnrollmentSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_staff or getattr(user, "role", None) == "admin":
            return self.queryset
        if getattr(user, "role", None) == "instructor":
            return self.queryset.filter(course__instructor=user)
        return self.queryset.filter(student=user)

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)

class ProgressViewSet(viewsets.ModelViewSet):
    queryset = Progress.objects.select_related("student", "course", "lesson").all()
    serializer_class = ProgressSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_staff or getattr(user, "role", None) == "admin":
            return self.queryset
        if getattr(user, "role", None) == "instructor":
            return self.queryset.filter(course__instructor=user)
        return self.queryset.filter(student=user)

    def perform_create(self, serializer):
        student = self.request.user
        course = serializer.validated_data["course"]
        lesson = serializer.validated_data["lesson"]
        if not course.enrollments.filter(student=student).exists() and course.instructor != student:
            raise PermissionDenied("You must be enrolled in the course.")
        percentage = serializer.validated_data.get("percentage", 0)
        percentage = max(0, min(100, percentage))
        serializer.save(student=student, percentage=percentage, completed=serializer.validated_data.get("completed", False), completed_at=timezone.now() if serializer.validated_data.get("completed", False) else None)

    def perform_update(self, serializer):
        instance = self.get_object()
        if instance.student != self.request.user and not self.request.user.is_staff and self.request.user.role != "admin":
            raise PermissionDenied("Not allowed.")
        percentage = serializer.validated_data.get("percentage", instance.percentage)
        percentage = max(0, min(100, percentage))
        completed = serializer.validated_data.get("completed", instance.completed)
        serializer.save(percentage=percentage, completed=completed, completed_at=timezone.now() if completed else None)

class FavoriteViewSet(viewsets.ModelViewSet):
    queryset = Favorite.objects.select_related("user", "course").all()
    serializer_class = FavoriteSerializer

    def get_queryset(self):
        return self.queryset.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class CourseAnalyticsView(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated]
    def get(self, request, course_id):
        course = Course.objects.get(id=course_id)
        if course.instructor != request.user and not request.user.is_staff and request.user.role != "admin":
            return Response({"detail": "Not allowed."}, status=status.HTTP_403_FORBIDDEN)
        data = {
            "course": course.title,
            "students": course.enrollments.count(),
            "completion_rate": course.progress_records.filter(completed=True).count(),
        }
        return Response(data)

class InstructorPendingListView(generics.ListAPIView):
    permission_classes = [IsAdminRole]
    serializer_class = None

    def get(self, request, *args, **kwargs):
        pending = InstructorProfile.objects.select_related("user").filter(is_pending=True)
        data = [
            {
                "id": p.id,
                "user": p.user.email,
                "bio": p.bio,
                "headline": p.headline,
                "created_at": p.created_at,
            }
            for p in pending
        ]
        return Response(data)

class InstructorApproveView(generics.GenericAPIView):
    permission_classes = [IsAdminRole]

    def patch(self, request, pk):
        profile = InstructorProfile.objects.select_related("user").get(pk=pk)
        profile.is_pending = False
        profile.verification_badge = True
        profile.save(update_fields=["is_pending", "verification_badge"])
        profile.user.is_instructor_approved = True
        profile.user.save(update_fields=["is_instructor_approved"])
        return Response({"detail": "Instructor approved."})

class InstructorRejectView(generics.GenericAPIView):
    permission_classes = [IsAdminRole]

    def patch(self, request, pk):
        profile = InstructorProfile.objects.select_related("user").get(pk=pk)
        profile.is_pending = False
        profile.verification_badge = False
        profile.save(update_fields=["is_pending", "verification_badge"])
        profile.user.is_instructor_approved = False
        profile.user.save(update_fields=["is_instructor_approved"])
        return Response({"detail": "Instructor rejected."})
