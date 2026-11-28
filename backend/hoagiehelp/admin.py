"""Django admin (/admin/) for moderators.

Moderators can find any post here and see who really wrote it, including anonymous posts
(the API hides that on purpose).
Give someone access with:  uv run python manage.py shell -c "from hoagiehelp.models import
CustomUser; CustomUser.objects.filter(net_id='NETID').update(is_staff=True, is_superuser=True)"
(they also need a password: uv run python manage.py changepassword NETID).
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from hoagiehelp.models import Answer, Comment, CustomUser, Heart, Notification, Question, StudyGroup, Tag


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
	list_display = ("id", "title", "user", "is_anonymous", "course", "hearts", "views", "created_at")
	list_filter = ("is_anonymous", "course", "created_at")
	search_fields = ("title", "details", "user__net_id", "user__first_name", "user__last_name")
	raw_id_fields = ("user",)


@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
	list_display = ("id", "question", "user", "is_anonymous", "hearts", "created_at")
	list_filter = ("is_anonymous", "created_at")
	search_fields = ("text", "user__net_id", "user__first_name", "user__last_name")
	raw_id_fields = ("question", "user")


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
	list_display = ("id", "answer", "user", "is_anonymous", "hearts", "created_at")
	list_filter = ("is_anonymous", "created_at")
	search_fields = ("text", "user__net_id", "user__first_name", "user__last_name")
	raw_id_fields = ("answer", "user")


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
	# Add, rename or remove tags here; questions can only use tags in this list
	list_display = ("id", "name")


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
	list_display = ("net_id", "first_name", "last_name", "class_year", "is_staff", "date_joined")
	search_fields = ("net_id", "first_name", "last_name", "email")
	fieldsets = (*UserAdmin.fieldsets, ("HoagieHelp", {"fields": ("net_id", "class_year", "hearts")}))


admin.site.register(StudyGroup)
admin.site.register(Heart)
admin.site.register(Notification)
