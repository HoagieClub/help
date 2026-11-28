from django.shortcuts import get_object_or_404
from rest_framework import generics, serializers
from rest_framework.permissions import IsAuthenticated

from hoagiehelp.api.hearts import IsHeartedMixin, with_is_hearted
from hoagiehelp.api.permissions import HidesAnonymousAuthorMixin, IsOwnerOrReadOnly
from hoagiehelp.models.answer import Answer
from hoagiehelp.models.comment import Comment


class CommentSerializer(HidesAnonymousAuthorMixin, IsHeartedMixin, serializers.ModelSerializer):
	heart_field = "comment"
	anonymous_field = "is_anonymous"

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
		# The answer comes from the URL, the author is the signed-in user, and hearts
		# change only through the heart endpoint, so a client can't set any of them
		read_only_fields = ("answer", "user", "hearts")


class CommentListView(generics.ListCreateAPIView):
	"""GET: an answer's comments, newest first. POST: comment on the answer."""

	serializer_class = CommentSerializer

	def get_answer(self) -> Answer:
		return get_object_or_404(Answer, pk=self.kwargs["answer_id"])

	def get_queryset(self):
		queryset = Comment.objects.filter(answer=self.get_answer()).order_by("-created_at")
		return with_is_hearted(queryset, self.request.user, "comment")

	def perform_create(self, serializer):
		serializer.save(answer=self.get_answer(), user=self.request.user)


class CommentDetailView(generics.RetrieveUpdateDestroyAPIView):
	"""GET one comment. PUT/PATCH/DELETE: only its author."""

	serializer_class = CommentSerializer
	permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]
	lookup_url_kwarg = "comment_id"

	def get_queryset(self):
		return with_is_hearted(Comment.objects.all(), self.request.user, "comment")
