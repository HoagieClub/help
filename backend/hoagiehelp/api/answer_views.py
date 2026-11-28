from django.shortcuts import get_object_or_404
from rest_framework import serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from hoagiehelp.api.hearts import IsHeartedMixin, with_is_hearted

from hoagiehelp.models.answer import Answer
from hoagiehelp.models.question import Question


class AnswerSerializer(IsHeartedMixin, serializers.ModelSerializer):
	heart_field = "answer"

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
		# The question comes from the URL and the author is always the authenticated
		# user, so neither can be client-supplied
		read_only_fields = ("question", "user")


class AnswerListView(APIView):
	"""Handle collection operations for answers under a question."""

	def get(self, request, question_id: str) -> Response:
		"""List all answers for a given question."""
		question = get_object_or_404(Question, pk=question_id)

		queryset = Answer.objects.filter(question=question).order_by("-created_at")
		queryset = with_is_hearted(queryset, request.user, "answer")

		serializer = AnswerSerializer(queryset, many=True, context={"request": request})
		return Response(serializer.data, status=status.HTTP_200_OK)

	def post(self, request, question_id: str) -> Response:
		"""Create a new answer associated with a given question."""
		question = get_object_or_404(Question, pk=question_id)

		serializer = AnswerSerializer(data=request.data, context={"request": request})
		if serializer.is_valid():
			serializer.save(question=question, user=request.user)
			return Response(serializer.data, status=status.HTTP_201_CREATED)

		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AnswerDetailView(APIView):
	"""Handle individual answer operations."""

	def get(self, request, answer_id: str) -> Response:
		"""Get all details associated with a given answer."""
		try:
			answer = Answer.objects.get(id=answer_id)
		except Answer.DoesNotExist:
			return Response({"detail": "Answer not found"}, status=status.HTTP_404_NOT_FOUND)
		serializer = AnswerSerializer(answer, context={"request": request})
		return Response(serializer.data)

	def put(self, request, answer_id: str) -> Response:
		"""Update an existing answer."""
		try:
			answer = Answer.objects.get(id=answer_id)
		except Answer.DoesNotExist:
			return Response({"detail": "Answer not found"}, status=status.HTTP_404_NOT_FOUND)
		serializer = AnswerSerializer(answer, data=request.data, context={"request": request})
		if serializer.is_valid():
			serializer.save()
			return Response(serializer.data)
		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

	def delete(self, request, answer_id: str) -> Response:
		"""Delete an existing answer."""
		try:
			answer = Answer.objects.get(id=answer_id)
		except Answer.DoesNotExist:
			return Response({"detail": "Answer not found"}, status=status.HTTP_404_NOT_FOUND)
		answer.delete()
		return Response(status=status.HTTP_204_NO_CONTENT)
