from django.db import migrations

# The official starting set of question tags. After this, manage tags in Django admin.
STARTING_TAGS = ["Class", "Assignments", "Exams", "Career", "Majors/Minors", "Social", "Other"]


def add_starting_tags(apps, schema_editor):
	Tag = apps.get_model("hoagiehelp", "Tag")
	for name in STARTING_TAGS:
		Tag.objects.get_or_create(name=name)
	# Remove old tags that no question uses. Any old tag still on a question is kept, so no
	# question loses a tag; rename or merge those in Django admin.
	Tag.objects.exclude(name__in=STARTING_TAGS).filter(question__isnull=True).delete()


class Migration(migrations.Migration):
	dependencies = [
		("hoagiehelp", "0002_rename_question_fields_and_free_tags"),
	]

	operations = [
		# Going back leaves the tags in place
		migrations.RunPython(add_starting_tags, migrations.RunPython.noop),
	]
