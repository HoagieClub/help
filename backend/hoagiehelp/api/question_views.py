from django.db.models import Count, F
from django.shortcuts import get_object_or_404
from rest_framework import generics, serializers, status
from rest_framework.decorators import api_view
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from hoagiehelp.api.hearts import IsHeartedMixin, with_is_hearted
from hoagiehelp.api.permissions import HidesAnonymousAuthorMixin, IsOwnerOrReadOnly
from hoagiehelp.models.question import Question
from hoagiehelp.models.tag import Tag


class QuestionSerializer(HidesAnonymousAuthorMixin, IsHeartedMixin, serializers.ModelSerializer):
	heart_field = "question"

	# Tags are sent and received by name, e.g. ["Exams", "Career"]. Only names in the Tag table work.
	tags = serializers.SlugRelatedField(slug_field="name", queryset=Tag.objects.all(), many=True, required=False)

	# Number of answers. Views annotate it in the query; get_answer_count falls back to a count.
	answer_count = serializers.SerializerMethodField()

	class Meta:
		model = Question
		fields = [
			"id",
			"user",
			"title",
			"tags",
			"course",
			"details",
			"created_at",
			"updated_at",
			"hearts",
			"views",
			"is_anonymous",
			"answer_count",
			"is_hearted",
		]
		# The author is always the signed-in user. Hearts and views change only through
		# their own endpoints, so a client can't set them.
		read_only_fields = ["user", "hearts", "views"]

	def get_answer_count(self, obj) -> int:
		if hasattr(obj, "answer_count"):
			return obj.answer_count
		return obj.answer_set.count()


def question_queryset(user):
	"""Questions with answer_count and is_hearted added in the same query."""
	queryset = Question.objects.annotate(answer_count=Count("answer", distinct=True)).prefetch_related("tags")
	return with_is_hearted(queryset, user, "question")


class QuestionPagination(PageNumberPagination):
	"""?page=2 for the next page; ?page_size= picks how many per page, up to 100.

	The response is {"count", "next", "previous", "results"}: next/previous are full URLs or null.
	"""

	page_size = 20
	page_size_query_param = "page_size"
	max_page_size = 100


class QuestionListView(generics.ListCreateAPIView):
	"""GET: list questions, newest first, 20 per page, filtered by ?title= and ?tags=.

	POST: ask a question.
	"""

	serializer_class = QuestionSerializer
	pagination_class = QuestionPagination

	def get_queryset(self):
		queryset = question_queryset(self.request.user).order_by("-created_at")

		title = self.request.query_params.get("title")
		tags = self.request.query_params.getlist("tags")
		if title:
			queryset = queryset.filter(title__icontains=title)
		if tags:
			queryset = queryset.filter(tags__name__in=tags).distinct()
		return queryset

	def perform_create(self, serializer):
		serializer.save(user=self.request.user)


class QuestionDetailView(generics.RetrieveUpdateDestroyAPIView):
	"""GET one question. PUT/PATCH/DELETE: only its author."""

	serializer_class = QuestionSerializer
	permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]
	lookup_url_kwarg = "question_id"

	def get_queryset(self):
		return question_queryset(self.request.user)


@api_view(["POST"])
def add_question_view(request, question_id: int) -> Response:
	"""Count one view of a question and return the new view count."""
	question = get_object_or_404(Question, id=question_id)

	# Add 1 in the database, not in Python, so two opens at once both count
	Question.objects.filter(id=question_id).update(views=F("views") + 1)
	question.refresh_from_db(fields=["views"])
	return Response({"views": question.views}, status=status.HTTP_200_OK)
