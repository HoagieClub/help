from django.db import migrations, models


class Migration(migrations.Migration):
	"""Give Question the same field names as Answer and Comment, and stop hard-coding tag names.

	RenameField keeps the data in each column; nothing is dropped.
	"""

	dependencies = [
		("hoagiehelp", "0001_initial"),
	]

	operations = [
		migrations.RenameField(model_name="question", old_name="create_time", new_name="created_at"),
		migrations.RenameField(model_name="question", old_name="last_updated_time", new_name="updated_at"),
		migrations.RenameField(model_name="question", old_name="view", new_name="views"),
		migrations.RenameField(model_name="question", old_name="user_is_anonymous", new_name="is_anonymous"),
		# Tag names come from the Tag table now, not a fixed list of choices in code
		migrations.AlterField(model_name="tag", name="name", field=models.CharField(max_length=30, unique=True)),
		migrations.AlterModelOptions(name="tag", options={"ordering": ["id"]}),
	]
