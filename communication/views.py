from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from users.permissions import IsAdminRole
from .models import Message, Notification, DiscussionThread, DiscussionPost
from .serializers import MessageSerializer, NotificationSerializer, DiscussionThreadSerializer, DiscussionPostSerializer

class MessageViewSet(viewsets.ModelViewSet):
    queryset = Message.objects.select_related("sender", "receiver", "course").all()
    serializer_class = MessageSerializer

    def get_queryset(self):
        user = self.request.user
        return self.queryset.filter(sender=user) | self.queryset.filter(receiver=user)

    def perform_create(self, serializer):
        serializer.save(sender=self.request.user)

    @action(detail=True, methods=["post"])
    def mark_read(self, request, pk=None):
        message = self.get_object()
        message.is_read = True
        message.save(update_fields=["is_read"])
        return Response({"detail": "Marked as read."})

class NotificationViewSet(viewsets.ModelViewSet):
    queryset = Notification.objects.select_related("user").all()
    serializer_class = NotificationSerializer

    def get_queryset(self):
        return self.queryset.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=["post"])
    def mark_read(self, request, pk=None):
        notification = self.get_object()
        notification.is_read = True
        notification.save(update_fields=["is_read"])
        return Response({"detail": "Marked as read."})

class DiscussionThreadViewSet(viewsets.ModelViewSet):
    queryset = DiscussionThread.objects.select_related("course", "created_by").all()
    serializer_class = DiscussionThreadSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class DiscussionPostViewSet(viewsets.ModelViewSet):
    queryset = DiscussionPost.objects.select_related("thread", "author").all()
    serializer_class = DiscussionPostSerializer

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)
