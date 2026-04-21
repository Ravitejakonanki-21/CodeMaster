from django.db import models
from django.contrib.auth.models import User
from subjects.models import Topic, Subject
from questions.models import MCQQuestion, MCQOption, CodingQuestion


class UserProgress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='progress')
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name='user_progress')
    is_completed = models.BooleanField(default=False)
    basic_done = models.BooleanField(default=False)
    intermediate_done = models.BooleanField(default=False)
    advanced_done = models.BooleanField(default=False)
    theory_read = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    last_accessed = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['user', 'topic']

    def __str__(self):
        return f"{self.user.username} → {self.topic.name}"


class UserMCQAttempt(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mcq_attempts')
    question = models.ForeignKey(MCQQuestion, on_delete=models.CASCADE)
    selected_option = models.ForeignKey(MCQOption, on_delete=models.SET_NULL, null=True)
    is_correct = models.BooleanField(default=False)
    attempted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-attempted_at']

    def __str__(self):
        return f"{self.user.username} — {'✓' if self.is_correct else '✗'} MCQ #{self.question.id}"


class UserCodingAttempt(models.Model):
    STATUS_CHOICES = [
        ('accepted', 'Accepted'),
        ('wrong_answer', 'Wrong Answer'),
        ('error', 'Runtime Error'),
        ('pending', 'Pending'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='coding_attempts')
    question = models.ForeignKey(CodingQuestion, on_delete=models.CASCADE)
    code = models.TextField()
    language = models.CharField(max_length=20, default='python')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    output = models.TextField(blank=True)
    error_message = models.TextField(blank=True)
    attempted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-attempted_at']

    def __str__(self):
        return f"{self.user.username} — {self.status} on '{self.question.title}'"


class Badge(models.Model):
    CONDITION_CHOICES = [
        ('topics_completed', 'Topics Completed'),
        ('mcqs_correct', 'MCQs Correct'),
        ('coding_solved', 'Coding Questions Solved'),
        ('streak', 'Day Streak'),
        ('subject_complete', 'Subject Complete'),
    ]

    name = models.CharField(max_length=100)
    icon = models.CharField(max_length=10, default='🏆')
    description = models.CharField(max_length=300)
    condition_type = models.CharField(max_length=30, choices=CONDITION_CHOICES)
    condition_value = models.IntegerField(default=1)

    def __str__(self):
        return f"{self.icon} {self.name}"


class UserBadge(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='badges')
    badge = models.ForeignKey(Badge, on_delete=models.CASCADE)
    earned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'badge']

    def __str__(self):
        return f"{self.user.username} earned {self.badge.name}"


class DailyStreak(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='streaks')
    date = models.DateField()
    activities_count = models.IntegerField(default=1)

    class Meta:
        unique_together = ['user', 'date']
        ordering = ['-date']

    def __str__(self):
        return f"{self.user.username} on {self.date}"


class BookmarkedQuestion(models.Model):
    QUESTION_TYPE_CHOICES = [('mcq', 'MCQ'), ('coding', 'Coding'), ('theory', 'Theory')]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookmarks')
    question_type = models.CharField(max_length=10, choices=QUESTION_TYPE_CHOICES)
    mcq = models.ForeignKey(MCQQuestion, on_delete=models.CASCADE, null=True, blank=True)
    coding = models.ForeignKey(CodingQuestion, on_delete=models.CASCADE, null=True, blank=True)
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-saved_at']
