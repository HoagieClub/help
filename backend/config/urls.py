"""URL configuration for hoagiehelp project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path

from hoagiehelp.api.answer_views import AnswerDetailView, AnswerListView
from hoagiehelp.api.comment_views import CommentDetailView, CommentListView
from hoagiehelp.api.heart_views import heart_answer, heart_comment, heart_question
from hoagiehelp.api.notification_views import NotificationListView, NotificationView
from hoagiehelp.api.question_views import QuestionDetailView, QuestionListView, add_question_view
from hoagiehelp.api.tag_views import TagListView
from hoagiehelp.api.study_group_views import StudyGroupDetailView, StudyGroupListView
from hoagiehelp.api.user_views import UserAnswersView, UserCommentsView, UserQuestionsView, UserView

# Ids are <int:...> so a non-number like /questions/abc/ is a 404, not a server error
urlpatterns = [
	path("admin/", admin.site.urls),
	# Questions
	path("questions/", QuestionListView.as_view(), name="question-list"),
	path("questions/<int:question_id>/", QuestionDetailView.as_view(), name="question-detail"),
	# Tags
	path("tags/", TagListView.as_view(), name="tag-list"),
	# Answers
	path("questions/<int:question_id>/answers/", AnswerListView.as_view(), name="answer-list"),
	path("answers/<int:answer_id>/", AnswerDetailView.as_view(), name="answer-detail"),
	# Comments
	path("answers/<int:answer_id>/comments/", CommentListView.as_view(), name="comment-list"),
	path("comments/<int:comment_id>/", CommentDetailView.as_view(), name="comment-detail"),
	# Study Groups
	path("study-groups/", StudyGroupListView.as_view(), name="studygroup-list"),
	path("study-groups/<int:studygroup_id>/", StudyGroupDetailView.as_view(), name="studygroup-detail"),
	# Users
	path("users/me/", UserView.as_view(), name="user-me"),
	path("users/<int:user_id>/questions/", UserQuestionsView.as_view(), name="user-questions"),
	path("users/<int:user_id>/answers/", UserAnswersView.as_view(), name="user-answers"),
	path("users/<int:user_id>/comments/", UserCommentsView.as_view(), name="user-comments"),
	# Notifications
	path("notifications/", NotificationListView.as_view(), name="get-notifications"),
	path("notifications/<int:notification_id>/", NotificationView.as_view(), name="notification-detail"),
	# Hearts
	path("questions/<int:question_id>/heart/", heart_question, name="heart_question"),
	path("answers/<int:answer_id>/heart/", heart_answer, name="heart_answer"),
	path("comments/<int:comment_id>/heart/", heart_comment, name="heart_comment"),
	# Views
	path("questions/<int:question_id>/view/", add_question_view, name="question_view"),
]
