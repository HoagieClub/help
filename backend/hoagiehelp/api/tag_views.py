from rest_framework import generics, serializers

from hoagiehelp.models.tag import Tag


class TagSerializer(serializers.ModelSerializer):
	class Meta:
		model = Tag
		fields = ("id", "name")


class TagListView(generics.ListAPIView):
	"""GET: every tag a question can use, in a fixed order. Tags are managed in Django admin."""

	serializer_class = TagSerializer
	queryset = Tag.objects.all()
