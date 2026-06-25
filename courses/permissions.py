from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsCourseInstructorOrAdmin(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.is_staff or getattr(request.user, "role", None) == "admin":
            return True
        return getattr(obj, "instructor_id", None) == request.user.id

class CanManageCourseContent(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.is_staff or getattr(request.user, "role", None) == "admin":
            return True
        course = getattr(obj, "course", obj)
        return getattr(course, "instructor_id", None) == request.user.id

class IsEnrolledOrInstructor(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.is_staff or getattr(request.user, "role", None) == "admin":
            return True
        if hasattr(obj, "course"):
            course = obj.course
        else:
            course = obj
        if getattr(course, "instructor_id", None) == request.user.id:
            return True
        return course.enrollments.filter(student=request.user).exists()
