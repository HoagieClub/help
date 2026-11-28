"""Tests for who can do what.

Covers editing only your own posts, anonymous authors staying hidden, per-user lists,
notifications, and bad ids.

Run only this file:  cd backend && uv run python manage.py test hoagiehelp.tests.test_access_rules
"""

from datetime import timedelta

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from hoagiehelp.models import CustomUser, Notification, StudyGroup
from hoagiehelp.models.answer import Answer
from hoagiehelp.models.comment import Comment
from hoagiehelp.models.question import Question


def make_user(net_id: str) -> CustomUser:
	return CustomUser.objects.create_user(
		username=net_id, net_id=net_id, class_year=2028, first_name=net_id.title(), last_name="Test"
	)


class AccessRulesTestCase(APITestCase):
	def setUp(self):
		self.alice = make_user("alice")
		self.bob = make_user("bob")
		self.client.force_authenticate(user=self.alice)

		# Bob's posts: Alice can read them but not change them
		self.question = Question.objects.create(user=self.bob, title="Bob's question", details="Details.")
		self.answer = Answer.objects.create(question=self.question, user=self.bob, text="Bob's answer.")
		self.comment = Comment.objects.create(answer=self.answer, user=self.bob, text="Bob's comment.")


class OwnershipTests(AccessRulesTestCase):
	def test_cannot_edit_or_delete_someone_elses_question(self):
		url = reverse("question-detail", args=[self.question.id])

		edit = self.client.patch(url, {"title": "Hacked"}, format="json")
		delete = self.client.delete(url)

		self.assertEqual(edit.status_code, status.HTTP_403_FORBIDDEN)
		self.assertEqual(delete.status_code, status.HTTP_403_FORBIDDEN)
		self.question.refresh_from_db()
		self.assertEqual(self.question.title, "Bob's question")

	def test_cannot_edit_or_delete_someone_elses_answer(self):
		url = reverse("answer-detail", args=[self.answer.id])

		self.assertEqual(self.client.patch(url, {"text": "Hacked"}, format="json").status_code, 403)
		self.assertEqual(self.client.delete(url).status_code, 403)
		self.assertTrue(Answer.objects.filter(id=self.answer.id).exists())

	def test_cannot_edit_or_delete_someone_elses_comment(self):
		url = reverse("comment-detail", args=[self.comment.id])

		self.assertEqual(self.client.patch(url, {"text": "Hacked"}, format="json").status_code, 403)
		self.assertEqual(self.client.delete(url).status_code, 403)
		self.assertTrue(Comment.objects.filter(id=self.comment.id).exists())

	def test_can_still_read_someone_elses_posts(self):
		self.assertEqual(self.client.get(reverse("question-detail", args=[self.question.id])).status_code, 200)
		self.assertEqual(self.client.get(reverse("answer-detail", args=[self.answer.id])).status_code, 200)
		self.assertEqual(self.client.get(reverse("comment-detail", args=[self.comment.id])).status_code, 200)

	def test_author_can_edit_own_answer(self):
		self.client.force_authenticate(user=self.bob)

		response = self.client.patch(reverse("answer-detail", args=[self.answer.id]), {"text": "Edited."})

		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.answer.refresh_from_db()
		self.assertEqual(self.answer.text, "Edited.")

	def test_client_cannot_set_hearts_or_views(self):
		self.client.force_authenticate(user=self.bob)

		self.client.patch(reverse("question-detail", args=[self.question.id]), {"hearts": 999, "view": 999})
		self.client.patch(reverse("answer-detail", args=[self.answer.id]), {"hearts": 999})

		self.question.refresh_from_db()
		self.answer.refresh_from_db()
		self.assertEqual((self.question.hearts, self.question.view, self.answer.hearts), (0, 0, 0))


class AnonymousAuthorTests(AccessRulesTestCase):
	def test_anonymous_question_hides_author_from_others(self):
		Question.objects.filter(id=self.question.id).update(user_is_anonymous=True)

		detail = self.client.get(reverse("question-detail", args=[self.question.id])).data
		listed = self.client.get(reverse("question-list")).data[0]

		self.assertIsNone(detail["user"])
		self.assertIsNone(listed["user"])

	def test_anonymous_answer_and_comment_hide_author_from_others(self):
		Answer.objects.filter(id=self.answer.id).update(is_anonymous=True)
		Comment.objects.filter(id=self.comment.id).update(is_anonymous=True)

		answer = self.client.get(reverse("answer-list", args=[self.question.id])).data[0]
		comment = self.client.get(reverse("comment-list", args=[self.answer.id])).data[0]

		self.assertIsNone(answer["user"])
		self.assertIsNone(comment["user"])

	def test_author_still_sees_themselves(self):
		Question.objects.filter(id=self.question.id).update(user_is_anonymous=True)
		self.client.force_authenticate(user=self.bob)

		detail = self.client.get(reverse("question-detail", args=[self.question.id])).data

		self.assertEqual(detail["user"], self.bob.id)

	def test_anonymous_post_is_still_listed_for_everyone(self):
		Question.objects.filter(id=self.question.id).update(user_is_anonymous=True)

		listed = self.client.get(reverse("question-list")).data

		self.assertEqual([q["title"] for q in listed], ["Bob's question"])
		self.assertTrue(listed[0]["user_is_anonymous"])

	def test_staff_see_who_wrote_anonymous_posts(self):
		Question.objects.filter(id=self.question.id).update(user_is_anonymous=True)
		Answer.objects.filter(id=self.answer.id).update(is_anonymous=True)
		moderator = make_user("mod")
		moderator.is_staff = True
		moderator.save()
		self.client.force_authenticate(user=moderator)

		question = self.client.get(reverse("question-detail", args=[self.question.id])).data
		answer = self.client.get(reverse("answer-detail", args=[self.answer.id])).data

		self.assertEqual(question["user"], self.bob.id)
		self.assertEqual(answer["user"], self.bob.id)

	def test_public_posts_show_author(self):
		detail = self.client.get(reverse("question-detail", args=[self.question.id])).data

		self.assertEqual(detail["user"], self.bob.id)


class UserPostsTests(AccessRulesTestCase):
	def setUp(self):
		super().setUp()
		Question.objects.create(user=self.bob, title="Bob's secret", details="Shh.", user_is_anonymous=True)
		Answer.objects.create(question=self.question, user=self.bob, text="Secret answer.", is_anonymous=True)
		Comment.objects.create(answer=self.answer, user=self.bob, text="Secret comment.", is_anonymous=True)

	def test_others_see_only_public_posts(self):
		questions = self.client.get(reverse("user-questions", args=[self.bob.id]))
		answers = self.client.get(reverse("user-answers", args=[self.bob.id]))
		comments = self.client.get(reverse("user-comments", args=[self.bob.id]))

		self.assertEqual(questions.status_code, status.HTTP_200_OK)
		self.assertEqual([q["title"] for q in questions.data], ["Bob's question"])
		self.assertEqual([a["text"] for a in answers.data], ["Bob's answer."])
		self.assertEqual([c["text"] for c in comments.data], ["Bob's comment."])

	def test_user_sees_all_their_own_posts(self):
		self.client.force_authenticate(user=self.bob)

		questions = self.client.get(reverse("user-questions", args=[self.bob.id])).data
		answers = self.client.get(reverse("user-answers", args=[self.bob.id])).data

		self.assertEqual(len(questions), 2)
		self.assertEqual(len(answers), 2)

	def test_staff_see_a_users_anonymous_posts(self):
		moderator = make_user("mod")
		moderator.is_staff = True
		moderator.save()
		self.client.force_authenticate(user=moderator)

		questions = self.client.get(reverse("user-questions", args=[self.bob.id])).data

		self.assertEqual(len(questions), 2)

	def test_missing_user_returns_404(self):
		response = self.client.get(reverse("user-questions", args=[999999]))

		self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class NotificationTests(AccessRulesTestCase):
	def setUp(self):
		super().setUp()
		self.mine = Notification.objects.create(user=self.alice, question=self.question, answer=self.answer)
		self.bobs = Notification.objects.create(user=self.bob, question=self.question, answer=self.answer)

	def test_list_shows_only_my_notifications(self):
		response = self.client.get(reverse("get-notifications"))

		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.assertEqual([n["id"] for n in response.data], [self.mine.id])

	def test_mark_read(self):
		response = self.client.post(reverse("notification-detail", args=[self.mine.id]), {"is_read": True})

		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.mine.refresh_from_db()
		self.assertTrue(self.mine.is_read)

	def test_someone_elses_notification_is_404(self):
		url = reverse("notification-detail", args=[self.bobs.id])

		self.assertEqual(self.client.get(url).status_code, status.HTTP_404_NOT_FOUND)
		self.assertEqual(self.client.delete(url).status_code, status.HTTP_404_NOT_FOUND)
		self.assertTrue(Notification.objects.filter(id=self.bobs.id).exists())


class StudyGroupTests(AccessRulesTestCase):
	def setUp(self):
		super().setUp()
		self.group = StudyGroup.objects.create(
			title="COS 226 review",
			leader=self.bob,
			meeting_datetime=timezone.now() + timedelta(days=1),
			max_spots=5,
		)

	def test_only_leader_can_edit_or_delete(self):
		url = reverse("studygroup-detail", args=[self.group.id])

		self.assertEqual(self.client.patch(url, {"title": "Mine now"}).status_code, 403)
		self.assertEqual(self.client.delete(url).status_code, 403)

	def test_members_cannot_be_set_by_the_client(self):
		self.client.force_authenticate(user=self.bob)

		self.client.patch(
			reverse("studygroup-detail", args=[self.group.id]), {"members": [self.alice.id]}, format="json"
		)

		self.assertEqual(self.group.members.count(), 0)


class BadIdTests(APITestCase):
	def setUp(self):
		self.client.force_authenticate(user=make_user("alice"))

	def test_non_number_id_is_404(self):
		# These used to reach the database with a string id and fail with a server error
		for path in ["/questions/abc/", "/answers/abc/", "/comments/abc/", "/questions/abc/heart/"]:
			response = self.client.get(path)
			self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND, path)
