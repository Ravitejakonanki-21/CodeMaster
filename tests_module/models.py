from django.db import models
from django.contrib.auth.models import User
from subjects.models import Topic, Subject
from questions.models import MCQQuestion, CodingQuestion


class TopicTest(models.Model):
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name='tests')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    time_limit_minutes = models.IntegerField(default=20)
    pass_score_percent = models.IntegerField(default=60)
    mcq_questions = models.ManyToManyField(MCQQuestion, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Test: {self.title}"

    def get_total_questions(self):
        return self.mcq_questions.count()


class MockTest(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    subjects = models.ManyToManyField(Subject, blank=True)
    mcq_questions = models.ManyToManyField(MCQQuestion, blank=True)
    time_limit_minutes = models.IntegerField(default=60)
    pass_score_percent = models.IntegerField(default=50)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Mock: {self.title}"


class TestAttempt(models.Model):
    TEST_TYPE_CHOICES = [('topic', 'Topic Test'), ('mock', 'Mock Test')]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='test_attempts')
    test_type = models.CharField(max_length=10, choices=TEST_TYPE_CHOICES)
    topic_test = models.ForeignKey(TopicTest, on_delete=models.CASCADE, null=True, blank=True)
    mock_test = models.ForeignKey(MockTest, on_delete=models.CASCADE, null=True, blank=True)
    score = models.IntegerField(default=0)
    total_questions = models.IntegerField(default=0)
    correct_answers = models.IntegerField(default=0)
    time_taken_seconds = models.IntegerField(default=0)
    passed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(auto_now_add=True)
    answers_json = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ['-completed_at']

    def __str__(self):
        return f"{self.user.username} — Score: {self.score}% on {self.test_type}"

    @property
    def score_percent(self):
        if self.total_questions == 0:
            return 0
        return round((self.correct_answers / self.total_questions) * 100)
