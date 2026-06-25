from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, InstructorProfile, StudentProfile

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    model = User
    list_display = ("email", "role", "is_staff", "is_active", "is_instructor_approved")
    list_filter = ("role", "is_staff", "is_active", "is_instructor_approved")
    search_fields = ("email",)
    ordering = ("email",)
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Permissions", {"fields": ("role", "is_active", "is_staff", "is_superuser", "groups", "user_permissions", "is_instructor_approved")}),
        ("Personal", {"fields": ("first_name", "last_name")}),
        ("Dates", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("email", "password1", "password2", "role", "is_staff", "is_active"),
        }),
    )

admin.site.register(InstructorProfile)
admin.site.register(StudentProfile)
