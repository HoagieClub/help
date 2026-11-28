"""Shared permission and privacy rules for the API views."""

from rest_framework import permissions, serializers


class IsOwnerOrReadOnly(permissions.BasePermission):
	"""Anyone signed in can read; only the owner can edit or delete.

	The owner is the user in the view's `owner_field` ("user" by default; study groups use "leader").
	"""

	message = "You can only change your own posts."

	def has_object_permission(self, request, view, obj) -> bool:
		if request.method in permissions.SAFE_METHODS:
			return True
		owner_field = getattr(view, "owner_field", "user")
		return getattr(obj, f"{owner_field}_id") == request.user.id


def can_see_anonymous_authors(user) -> bool:
	"""Staff (moderators) can see who wrote anonymous posts, e.g. to act on a harmful post."""
	return bool(user and user.is_authenticated and user.is_staff)


class HidesAnonymousAuthorMixin(serializers.Serializer):
	"""Sends `user: null` on anonymous posts, except to the author and to staff.

	The post itself is shown to everyone, and the real author is always saved in the database.
	Only the author's id is left out of the response.

	Each serializer sets `anonymous_field` to its model's flag ("is_anonymous" or "user_is_anonymous").
	Needs the request in the serializer context; DRF's generic views add it.
	"""

	anonymous_field: str = "is_anonymous"

	def to_representation(self, instance):
		data = super().to_representation(instance)
		if getattr(instance, self.anonymous_field, False):
			request = self.context.get("request")
			viewer = getattr(request, "user", None)
			if getattr(viewer, "id", None) != instance.user_id and not can_see_anonymous_authors(viewer):
				data["user"] = None
		return data
