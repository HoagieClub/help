from rest_framework import generics, serializers
from rest_framework.permissions import IsAuthenticated

from hoagiehelp.api.permissions import IsOwnerOrReadOnly
from hoagiehelp.models.studygroup import StudyGroup


class StudyGroupSerializer(serializers.ModelSerializer):
	class Meta:
		model = StudyGroup
		fields = (
			"id",
			"title",
			"description",
			"leader",
			"meeting_datetime",
			"max_spots",
			"members",
			"created_at",
			"updated_at",
		)
		# Members can't be set by the client: otherwise anyone could add or remove anyone.
		# Joining and leaving get their own endpoints when study groups come back.
		read_only_fields = ("id", "leader", "members", "created_at", "updated_at")


class StudyGroupListView(generics.ListCreateAPIView):
	"""GET: list study groups. POST: create one led by the signed-in user."""

	serializer_class = StudyGroupSerializer
	queryset = StudyGroup.objects.prefetch_related("members")

	def perform_create(self, serializer):
		serializer.save(leader=self.request.user)


class StudyGroupDetailView(generics.RetrieveUpdateDestroyAPIView):
	"""GET one study group. PUT/PATCH/DELETE: only its leader."""

	serializer_class = StudyGroupSerializer
	permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]
	queryset = StudyGroup.objects.prefetch_related("members")
	lookup_url_kwarg = "studygroup_id"
	owner_field = "leader"
