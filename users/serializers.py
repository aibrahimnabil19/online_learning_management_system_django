from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from .models import User, InstructorProfile, StudentProfile

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "email", "first_name", "last_name", "role", "is_instructor_approved")
        read_only_fields = ("is_instructor_approved",)

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password2 = serializers.CharField(write_only=True)
    role = serializers.ChoiceField(choices=User.Role.choices, default=User.Role.STUDENT)

    class Meta:
        model = User
        fields = ("email", "password", "password2", "first_name", "last_name", "role")

    def validate(self, attrs):
        if attrs["password"] != attrs["password2"]:
            raise serializers.ValidationError({"password": "Passwords do not match."})
        validate_password(attrs["password"])
        return attrs

    def create(self, validated_data):
        validated_data.pop("password2")
        role = validated_data.pop("role", User.Role.STUDENT)
        is_approved = role != User.Role.INSTRUCTOR
        user = User.objects.create_user(role=role, is_instructor_approved=is_approved, **validated_data)
        if role == User.Role.INSTRUCTOR:
            InstructorProfile.objects.create(user=user, is_pending=True)
        else:
            StudentProfile.objects.create(user=user)
        return user

class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

class PasswordResetSerializer(serializers.Serializer):
    email = serializers.EmailField()
    new_password = serializers.CharField(write_only=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        if attrs["new_password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({"confirm_password": "Passwords do not match."})
        validate_password(attrs["new_password"])
        return attrs

class InstructorApprovalSerializer(serializers.ModelSerializer):
    class Meta:
        model = InstructorProfile
        fields = ("id", "user", "bio", "headline", "verification_badge", "is_pending", "created_at")
        read_only_fields = ("verification_badge", "created_at")
