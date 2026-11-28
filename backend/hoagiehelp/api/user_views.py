from django.shortcuts import get_object_or_404
from rest_framework import generics, serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from hoagiehelp.api.answer_views import AnswerSerializer
from hoagiehelp.api.comment_views import CommentSerializer
from hoagiehelp.api.hearts import with_is_hearted
from hoagiehelp.api.permissions import can_see_anonymous_authors
from hoagiehelp.api.question_views import QuestionSerializer, question_queryset
from hoagiehelp.models.answer import Answer
from hoagiehelp.models.comment import Comment
from hoagiehelp.models.user import CustomUser


class UserSerializer(serializers.ModelSerializer):
	class Meta:
		model = CustomUser
		fields = (
			"net_id",
			"class_year",
			"first_name",
			"last_name",
			"username",
			"email",
		)
		read_only_fields = ("net_id", "email")


class UserView(APIView):
	def get(self, request) -> Response:
		"""Return the signed-in user's data."""
		serializer = UserSerializer(request.user)
		return Response(serializer.data, status=status.HTTP_200_OK)

	def post(self, request) -> Response:
		"""Update first_name, last_name, class_year and username for the signed-in user."""
		serializer = UserSerializer(request.user, data=request.data, partial=True)
		serializer.is_valid(raise_exception=True)
		serializer.save()
		return Response(serializer.data, status=status.HTTP_200_OK)


class UserPostsView(generics.ListAPIView):
	"""Base for listing one user's posts, newest first.

	Other people only see the user's public posts, so a profile can't reveal who wrote an
	anonymous post. The user and staff see their anonymous ones too.
	"""

	def get_target_user(self) -> CustomUser:
		return get_object_or_404(CustomUser, id=self.kwargs["user_id"])

	def only_public(self, target_user: CustomUser) -> bool:
		viewer = self.request.user
		return viewer.id != target_user.id and not can_see_anonymous_authors(viewer)


class UserQuestionsView(UserPostsView):
	serializer_class = QuestionSerializer

	def get_queryset(self):
		target_user = self.get_target_user()
		queryset = question_queryset(self.request.user).filter(user=target_user).order_by("-create_time")
		if self.only_public(target_user):
			queryset = queryset.filter(user_is_anonymous=False)
		return queryset


class UserAnswersView(UserPostsView):
	serializer_class = AnswerSerializer

	def get_queryset(self):
		target_user = self.get_target_user()
		queryset = Answer.objects.filter(user=target_user).order_by("-created_at")
		if self.only_public(target_user):
			queryset = queryset.filter(is_anonymous=False)
		return with_is_hearted(queryset, self.request.user, "answer")


class UserCommentsView(UserPostsView):
	serializer_class = CommentSerializer

	def get_queryset(self):
		target_user = self.get_target_user()
		queryset = Comment.objects.filter(user=target_user).order_by("-created_at")
		if self.only_public(target_user):
			queryset = queryset.filter(is_anonymous=False)
		return with_is_hearted(queryset, self.request.user, "comment")
