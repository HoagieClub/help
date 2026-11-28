from django.shortcuts import get_object_or_404
from rest_framework import generics, serializers
from rest_framework.permissions import IsAuthenticated

from hoagiehelp.api.hearts import IsHeartedMixin, with_is_hearted
from hoagiehelp.api.permissions import HidesAnonymousAuthorMixin, IsOwnerOrReadOnly
from hoagiehelp.models.answer import Answer
from hoagiehelp.models.question import Question


class AnswerSerializer(HidesAnonymousAuthorMixin, IsHeartedMixin, serializers.ModelSerializer):
	heart_field = "answer"
	anonymous_field = "is_anonymous"

	class Meta:
		model = Answer
		fields = (
			"id",
			"question",
			"user",
			"text",
			"hearts",
			"created_at",
			"updated_at",
			"is_anonymous",
			"is_hearted",
		)
		# The question comes from the URL, the author is the signed-in user, and hearts
		# change only through the heart endpoint, so a client can't set any of them
		read_only_fields = ("question", "user", "hearts")


class AnswerListView(generics.ListCreateAPIView):
	"""GET: a question's answers, newest first. POST: answer the question."""

	serializer_class = AnswerSerializer

	def get_question(self) -> Question:
		return get_object_or_404(Question, pk=self.kwargs["question_id"])

	def get_queryset(self):
		queryset = Answer.objects.filter(question=self.get_question()).order_by("-created_at")
		return with_is_hearted(queryset, self.request.user, "answer")

	def perform_create(self, serializer):
		serializer.save(question=self.get_question(), user=self.request.user)


class AnswerDetailView(generics.RetrieveUpdateDestroyAPIView):
	"""GET one answer. PUT/PATCH/DELETE: only its author."""

	serializer_class = AnswerSerializer
	permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]
	lookup_url_kwarg = "answer_id"

	def get_queryset(self):
		return with_is_hearted(Answer.objects.all(), self.request.user, "answer")
