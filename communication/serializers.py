from rest_framework import serializers
from .models import Message, Notification, DiscussionThread, DiscussionPost

class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ("id", "sender", "receiver", "course", "subject", "body", "is_read", "created_at")
        read_only_fields = ("sender", "is_read", "created_at")

class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ("id", "user", "title", "message", "is_read", "created_at")
        read_only_fields = ("created_at",)

class DiscussionThreadSerializer(serializers.ModelSerializer):
    class Meta:
        model = DiscussionThread
        fields = ("id", "course", "title", "created_by", "created_at")
        read_only_fields = ("created_by", "created_at")

class DiscussionPostSerializer(serializers.ModelSerializer):
    class Meta:
        model = DiscussionPost
        fields = ("id", "thread", "author", "content", "created_at")
        read_only_fields = ("author", "created_at")
