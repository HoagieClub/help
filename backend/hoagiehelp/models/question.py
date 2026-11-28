from django.db import models

from hoagiehelp.models.tag import Tag
from hoagiehelp.models.user import CustomUser


class Question(models.Model):
	"""Represents a question posted by a user."""

	id = models.AutoField(primary_key=True)
	user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
	title = models.CharField(max_length=255)
	tags = models.ManyToManyField(Tag)
	course = models.CharField(max_length=100, blank=True, null=True, db_index=True)
	details = models.TextField()
	hearts = models.PositiveIntegerField(default=0)
	views = models.PositiveIntegerField(default=0)
	is_anonymous = models.BooleanField(default=False)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		db_table = "Question"

	def __str__(self):
		return f"Question(id={self.id}, title={self.title})"
