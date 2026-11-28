"""Tests for hearts and the `is_hearted` field on questions, answers and comments.

Run only this file:  cd backend && uv run python manage.py test hoagiehelp.tests.test_heart_views

The bug these guard against: after hearting a post and refreshing, the page showed an empty
heart because GET didn't say the user had hearted it. Clicking it then removed the heart.
"""

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from hoagiehelp.models import CustomUser
from hoagiehelp.models.answer import Answer
from hoagiehelp.models.comment import Comment
from hoagiehelp.models.question import Question


class IsHeartedTests(APITestCase):
	def setUp(self):
		self.alice = CustomUser.objects.create_user(
			username="alice", net_id="alice", class_year=2028, first_name="Alice", last_name="Lee"
		)
		self.bob = CustomUser.objects.create_user(
			username="bob", net_id="bob", class_year=2027, first_name="Bob", last_name="Kim"
		)
		self.client.force_authenticate(user=self.alice)

		self.question = Question.objects.create(
			user=self.bob, title="Best way to study for COS 226?", details="Midterm soon."
		)
		self.answer = Answer.objects.create(question=self.question, user=self.bob, text="Practice exams.")
		self.comment = Comment.objects.create(answer=self.answer, user=self.bob, text="Agreed.")

	def test_question_is_hearted_after_refresh(self):
		self.client.post(reverse("heart_question", args=[self.question.id]))

		# "Refresh": both the list and the detail page say Alice hearted it
		listed = self.client.get(reverse("question-list")).data["results"][0]
		detail = self.client.get(reverse("question-detail", args=[self.question.id])).data
		self.assertTrue(listed["is_hearted"])
		self.assertTrue(detail["is_hearted"])
		self.assertEqual(detail["hearts"], 1)

	def test_answer_is_hearted_after_refresh(self):
		self.client.post(reverse("heart_answer", args=[self.answer.id]))

		listed = self.client.get(reverse("answer-list", args=[self.question.id])).data[0]
		detail = self.client.get(reverse("answer-detail", args=[self.answer.id])).data
		self.assertTrue(listed["is_hearted"])
		self.assertTrue(detail["is_hearted"])

	def test_comment_is_hearted_after_refresh(self):
		self.client.post(reverse("heart_comment", args=[self.comment.id]))

		listed = self.client.get(reverse("comment-list", args=[self.answer.id])).data[0]
		detail = self.client.get(reverse("comment-detail", args=[self.comment.id])).data
		self.assertTrue(listed["is_hearted"])
		self.assertTrue(detail["is_hearted"])

	def test_is_hearted_is_per_user(self):
		self.client.post(reverse("heart_question", args=[self.question.id]))

		# Bob didn't heart it, so he sees an empty heart but the same count
		self.client.force_authenticate(user=self.bob)
		detail = self.client.get(reverse("question-detail", args=[self.question.id])).data
		self.assertFalse(detail["is_hearted"])
		self.assertEqual(detail["hearts"], 1)

	def test_not_hearted_by_default(self):
		detail = self.client.get(reverse("question-detail", args=[self.question.id])).data
		self.assertFalse(detail["is_hearted"])

	def test_heart_twice_removes_it(self):
		url = reverse("heart_question", args=[self.question.id])

		first = self.client.post(url)
		second = self.client.post(url)

		self.assertEqual(first.status_code, status.HTTP_200_OK)
		self.assertEqual(first.data, {"hearts": 1, "is_hearted": True})
		self.assertEqual(second.data, {"hearts": 0, "is_hearted": False})
		detail = self.client.get(reverse("question-detail", args=[self.question.id])).data
		self.assertFalse(detail["is_hearted"])
