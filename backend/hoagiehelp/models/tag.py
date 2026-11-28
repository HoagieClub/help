from django.db import models


class Tag(models.Model):
	"""A topic tag on a question, like "Exams" or "Career".

	The tags live in this table rather than as fixed choices in code, so adding, renaming or
	removing one is a data change (Django admin or a data migration), not a code change. Questions
	can still only use tags that exist here. The starting set is added in migration 0003.
	"""

	id = models.AutoField(primary_key=True)
	name = models.CharField(max_length=30, unique=True)

	class Meta:
		db_table = "Tag"
		ordering = ["id"]

	def __str__(self):
		return f"Tag: {self.name}"
