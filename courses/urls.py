from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CategoryViewSet, CourseViewSet, LessonViewSet, EnrollmentViewSet, ProgressViewSet, FavoriteViewSet,
    CourseAnalyticsView, InstructorPendingListView, InstructorApproveView, InstructorRejectView
)

router = DefaultRouter()
router.register(r"categories", CategoryViewSet, basename="categories")
router.register(r"courses", CourseViewSet, basename="courses")
router.register(r"lessons", LessonViewSet, basename="lessons")
router.register(r"enrollments", EnrollmentViewSet, basename="enrollments")
router.register(r"progress", ProgressViewSet, basename="progress")
router.register(r"favorites", FavoriteViewSet, basename="favorites")

urlpatterns = [
    path("", include(router.urls)),
    path("admin/instructors/pending/", InstructorPendingListView.as_view(), name="pending-instructors"),
    path("admin/instructors/<int:pk>/approve/", InstructorApproveView.as_view(), name="approve-instructor"),
    path("admin/instructors/<int:pk>/reject/", InstructorRejectView.as_view(), name="reject-instructor"),
    path("courses/<int:course_id>/analytics/", CourseAnalyticsView.as_view(), name="course-analytics"),
]
