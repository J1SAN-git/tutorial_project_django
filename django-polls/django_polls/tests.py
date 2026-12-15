import datetime

from django.test import TestCase
from django.utils import timezone
from django.urls import reverse

from .models import Question,Choice

def create_question(question_text, days):
	"""
	Create a question with the given 'question_text' and published the
	given number of 'days' offset to now(Negative number for questions published
	in the past and positive for questions that have yet to be published)
	"""
	time = timezone.now() + datetime.timedelta(days=days)
	return Question.objects.create(question_text=question_text, pub_date=time)

def create_question_with_choice(question_text, days, choice_text="Choice"):
	"""
	create a question in the same way as create_question() and adds a choice
	to the question with the given "choice_text".
	"""
	q = create_question(question_text,days)
	q.save()
	Choice.objects.create(question=q, choice_text=choice_text)
	return q



class QuestionDetailViewTests(TestCase):
	def test_future_question(self):
		"""
		The detail view of questions with a 'pub_date' in the future
		returns a 404 not found
		"""
		future_question = create_question(question_text="future question", days=30)
		url = reverse("polls:details", args=(future_question.id,))
		response = self.client.get(url)
		self.assertEqual(response.status_code, 404)

	def test_past_question(self):
		"""
		The detail view of questions with 'pub_date' in the past
		displays the question's text
		"""
		past_question = create_question(question_text="past question?", days=-30)
		url = reverse("polls:details", args=(past_question.id,))
		response = self.client.get(url)
		self.assertContains(response, past_question.question_text)



class QuestionIndexViewTests(TestCase):
	def test_no_questions(self):
		"""
		If no questions exists, an appropriate message is displayed
		"""
		response = self.client.get(reverse("polls:index"))
		self.assertEqual(response.status_code, 200)
		self.assertContains(response, "No polls are available.")
		self.assertQuerySetEqual(response.context["latest_question_list"], [])

	def test_past_question(self):
		"""
		Questions with a past 'pub_date' are displayed
		on the index page.
		"""
		question = create_question(question_text="Hey! How are you?", days=-5)
		response = self.client.get(reverse("polls:index"))
		self.assertQuerySetEqual(response.context["latest_question_list"], [question])

	def test_future_question(self):
		"""
		Questions with a future 'pub_date' aren't displayed
		on the index page.
		"""
		create_question(question_text="Did the AI bubble pop?", days=10)
		response = self.client.get(reverse("polls:index"))
		self.assertContains(response, "No polls are available.")
		self.assertQuerySetEqual(response.context["latest_question_list"], [])

	def test_future_and_past_questions(self):
		"""
		Even if both future and past questions exist only
		past questions are displayed
		"""
		past_question = create_question(question_text="past question", days=-30)
		create_question(question_text="future question", days=30)
		response = self.client.get(reverse("polls:index"))
		self.assertQuerySetEqual(response.context["latest_question_list"], [past_question])

	def test_two_past_questions(self):
		"""
		The questions index page may contain more than two questions
		"""
		question1 = create_question(question_text="past q 1", days=-30)
		question2 = create_question(question_text="past q 2", days=-20)
		response = self.client.get(reverse("polls:index"))
		self.assertQuerySetEqual(response.context["latest_question_list"], [question2, question1], ordered=False)



class QuestionModelTests(TestCase):
	def test_was_published_recently_with_future_date(self):
		"""
		was_published_recently() returns false for question whose
		pub_date is in future
		"""
		time = timezone.now() + datetime.timedelta(days=30)
		future_question = Question(pub_date = time)
		self.assertIs(future_question.was_published_recently(), False)

	def test_was_published_recently_with_old_question(self):
		"""
		was_published_recently() returns false for question whose
		pub_date is older than one day
		"""
		time = timezone.now() - datetime.timedelta(days=5)
		old_question = Question(pub_date=time)
		self.assertIs(old_question.was_published_recently(), False)

	def test_was_published_recently_with_recent_question(self):
		"""
		was_published_recently() returns false for question whose
		pub_date is within the last day
		"""
		time = timezone.now() - datetime.timedelta(hours=23,minutes=59,seconds=59)
		recent_question = Question(pub_date=time)
		self.assertIs(recent_question.was_published_recently(), True)


class VoteViewTests(TestCase):
	def test_was_choice_selected(self):
		"""
		vote() returns an error message on top of the choices
		when no choice has been selected when clicking vote button
		"""
		question = create_question_with_choice(question_text="How's the weather?",days=10,choice_text="It's choice, alright!?")
		response = self.client.get(reverse("polls:vote",args=[question.id]), {})
		self.assertEqual(response.context['error_message'], "You didn't select a choice")
		