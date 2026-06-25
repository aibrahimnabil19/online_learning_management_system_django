from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import MessageViewSet, NotificationViewSet, DiscussionThreadViewSet, DiscussionPostViewSet

router = DefaultRouter()
router.register(r"messages", MessageViewSet, basename="messages")
router.register(r"notifications", NotificationViewSet, basename="notifications")
router.register(r"threads", DiscussionThreadViewSet, basename="threads")
router.register(r"posts", DiscussionPostViewSet, basename="posts")

urlpatterns = [path("", include(router.urls))]
