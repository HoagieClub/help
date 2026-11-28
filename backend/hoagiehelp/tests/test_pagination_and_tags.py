"""Tests for the paginated question list and for tags.

Run only this file:  cd backend && uv run python manage.py test hoagiehelp.tests.test_pagination_and_tags
"""

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from hoagiehelp.models import CustomUser, Tag
from hoagiehelp.models.question import Question

STARTING_TAGS = ["Class", "Assignments", "Exams", "Career", "Majors/Minors", "Social", "Other"]


class PaginationTests(APITestCase):
	def setUp(self):
		self.alice = CustomUser.objects.create_user(username="alice", net_id="alice", class_year=2028)
		self.client.force_authenticate(user=self.alice)
		# 25 questions: one more page than the default 20
		for i in range(25):
			Question.objects.create(user=self.alice, title=f"Question {i}", details="Details.")

	def test_first_page_has_20_newest_first(self):
		response = self.client.get(reverse("question-list"))

		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.assertEqual(response.data["count"], 25)
		self.assertEqual(len(response.data["results"]), 20)
		self.assertEqual(response.data["results"][0]["title"], "Question 24")
		self.assertIsNone(response.data["previous"])
		self.assertIn("page=2", response.data["next"])

	def test_second_page_has_the_rest(self):
		response = self.client.get(reverse("question-list"), {"page": 2})

		self.assertEqual(len(response.data["results"]), 5)
		self.assertIsNone(response.data["next"])

	def test_page_size_can_be_set_up_to_100(self):
		small = self.client.get(reverse("question-list"), {"page_size": 5})
		huge = self.client.get(reverse("question-list"), {"page_size": 1000})

		self.assertEqual(len(small.data["results"]), 5)
		self.assertEqual(len(huge.data["results"]), 25)

	def test_page_past_the_end_is_404(self):
		response = self.client.get(reverse("question-list"), {"page": 99})

		self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class TagTests(APITestCase):
	def setUp(self):
		self.alice = CustomUser.objects.create_user(username="alice", net_id="alice", class_year=2028)
		self.client.force_authenticate(user=self.alice)

	def test_starting_tags_exist_in_order(self):
		# Added by migration 0003, which the test database runs too
		response = self.client.get(reverse("tag-list"))

		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.assertEqual([t["name"] for t in response.data], STARTING_TAGS)

	def test_ask_with_tags_by_name(self):
		payload = {"title": "Is ORF 245 curved?", "details": "Wondering.", "tags": ["Exams", "Class"]}

		response = self.client.post(reverse("question-list"), payload, format="json")

		self.assertEqual(response.status_code, status.HTTP_201_CREATED)
		self.assertCountEqual(response.data["tags"], ["Exams", "Class"])
		question = Question.objects.get(id=response.data["id"])
		self.assertCountEqual(question.tags.values_list("name", flat=True), ["Exams", "Class"])

	def test_unknown_tag_is_rejected(self):
		payload = {"title": "Title", "details": "Details.", "tags": ["Not a tag"]}

		response = self.client.post(reverse("question-list"), payload, format="json")

		self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
		self.assertIn("tags", response.data)

	def test_filter_list_by_tag(self):
		exams = Question.objects.create(user=self.alice, title="Exam question", details="Details.")
		exams.tags.add(Tag.objects.get(name="Exams"))
		Question.objects.create(user=self.alice, title="Untagged", details="Details.")

		response = self.client.get(reverse("question-list"), {"tags": "Exams"})

		self.assertEqual([q["title"] for q in response.data["results"]], ["Exam question"])
