"""Shared helpers for telling the signed-in user whether they hearted a post."""

from django.db.models import Exists, OuterRef
from rest_framework import serializers

from hoagiehelp.models.heart import Heart


def with_is_hearted(queryset, user, heart_field: str):
	"""Add `is_hearted` to every row in one query, instead of one query per row.

	heart_field is the Heart field that points at the row: "question", "answer" or "comment".
	"""
	return queryset.annotate(is_hearted=Exists(Heart.objects.filter(user_id=user.pk, **{heart_field: OuterRef("pk")})))


class IsHeartedMixin(serializers.Serializer):
	"""Adds a read-only `is_hearted` field: whether the signed-in user hearted this post.

	Uses the `is_hearted` annotation from with_is_hearted when the view added it. Otherwise it
	checks the database, using the request in the serializer context.
	"""

	# Set by each serializer: the Heart field that points at the model
	heart_field: str = ""

	is_hearted = serializers.SerializerMethodField()

	def get_is_hearted(self, obj) -> bool:
		if hasattr(obj, "is_hearted"):
			return bool(obj.is_hearted)
		request = self.context.get("request")
		if request is None or not request.user.is_authenticated:
			return False
		return Heart.objects.filter(user=request.user, **{self.heart_field: obj}).exists()
