from rest_framework import generics, serializers

from hoagiehelp.models.notification import Notification


class NotificationSerializer(serializers.ModelSerializer):
	class Meta:
		model = Notification
		fields = [
			"id",
			"user",
			"question",
			"answer",
			"comment",
			"is_read",
			"created_at",
		]
		# Only is_read can change
		read_only_fields = ["id", "user", "question", "answer", "comment", "created_at"]


class NotificationListView(generics.ListAPIView):
	"""GET: the signed-in user's notifications, newest first."""

	serializer_class = NotificationSerializer

	def get_queryset(self):
		return Notification.objects.filter(user=self.request.user).order_by("-created_at")


class NotificationView(generics.RetrieveUpdateDestroyAPIView):
	"""GET, update (is_read) or DELETE one of the signed-in user's notifications.

	Other users' notifications are 404, not 403, so ids don't leak.
	"""

	serializer_class = NotificationSerializer
	lookup_url_kwarg = "notification_id"

	def get_queryset(self):
		return Notification.objects.filter(user=self.request.user)

	def post(self, request, *args, **kwargs):
		# Kept for existing callers: POST updates like PATCH
		return self.partial_update(request, *args, **kwargs)
