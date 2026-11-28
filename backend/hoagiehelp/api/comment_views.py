from django.shortcuts import get_object_or_404
from rest_framework import serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from hoagiehelp.api.hearts import IsHeartedMixin, with_is_hearted

from hoagiehelp.models.comment import Comment
from hoagiehelp.models.answer import Answer


# Comment Serializer
class CommentSerializer(IsHeartedMixin, serializers.ModelSerializer):
	heart_field = "comment"

	class Meta:
		model = Comment
		fields = (
			"id",
			"answer",
			"user",
			"text",
			"hearts",
			"is_anonymous",
			"is_hearted",
			"created_at",
			"updated_at",
		)
		# The answer comes from the URL and the author is always the authenticated
		# user, so neither can be client-supplied
		read_only_fields = ("answer", "user")


class CommentListView(APIView):
	"""Handle collection operations for comments under an answer."""

	def get(self, request, answer_id: str) -> Response:
		"""List all comments for a given answer."""
		answer = get_object_or_404(Answer, pk=answer_id)

		queryset = Comment.objects.filter(answer=answer).order_by("-created_at")
		queryset = with_is_hearted(queryset, request.user, "comment")

		serializer = CommentSerializer(queryset, many=True, context={"request": request})
		return Response(serializer.data, status=status.HTTP_200_OK)

	def post(self, request, answer_id: str) -> Response:
		"""Create a new comment associated with a given answer."""
		answer = get_object_or_404(Answer, pk=answer_id)

		serializer = CommentSerializer(data=request.data, context={"request": request})

		if serializer.is_valid():
			serializer.save(answer=answer, user=request.user)
			return Response(serializer.data, status=status.HTTP_201_CREATED)

		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CommentDetailView(APIView):
	"""Handle individual comment operations."""

	def get(self, request, comment_id: str) -> Response:
		"""Get all details associated with a given comment."""
		comment = get_object_or_404(Comment, id=comment_id)
		serializer = CommentSerializer(comment, context={"request": request})

		return Response(serializer.data, status=status.HTTP_200_OK)

	def put(self, request, comment_id: str) -> Response:
		"""Update an existing comment."""
		comment = get_object_or_404(Comment, id=comment_id)
		serializer = CommentSerializer(comment, data=request.data, context={"request": request})

		if serializer.is_valid():
			serializer.save()
			return Response(serializer.data)

		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

	def delete(self, request, comment_id: str) -> Response:
		"""Delete an existing comment."""
		comment = get_object_or_404(Comment, id=comment_id)
		comment.delete()

		return Response(status=status.HTTP_204_NO_CONTENT)
