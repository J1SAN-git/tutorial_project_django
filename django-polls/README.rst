============
django-polls
============

django-polls is a Django app to conduct web-based polls. For each 
question, visitors can choose between a fixed number of answers.

Detailed documentation is in the "docs" directory.

Quick start
-----------

1. Add polls to your INSTALLED_APPS setting like this::
	INSTALLED_APPS = [
		..,
		"django-polls",
	]

2. Include the polls URLconf in your project like this::

	path("polls/", Include("django-polls.urls"))

3. Run ``python manage.py migrate`` to create the models.

4. Start the development sever and visit the admin to create a poll.

5. Vists ``/polls/`` url to participate in the poll.
