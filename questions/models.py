from django.db import models
from subjects.models import Topic


DIFFICULTY_CHOICES = [
    ('basic', 'Basic'),
    ('intermediate', 'Intermediate'),
    ('advanced', 'Advanced'),
]


class MCQQuestion(models.Model):
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name='mcqs')
    question_text = models.TextField()
    difficulty = models.CharField(max_length=15, choices=DIFFICULTY_CHOICES, default='basic')
    explanation = models.TextField(blank=True, help_text='Explanation shown after answering')
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['difficulty', 'order']

    def __str__(self):
        return f"[MCQ:{self.difficulty}] {self.question_text[:60]}"

    def get_correct_option(self):
        return self.options.filter(is_correct=True).first()


class MCQOption(models.Model):
    question = models.ForeignKey(MCQQuestion, on_delete=models.CASCADE, related_name='options')
    option_text = models.CharField(max_length=500)
    is_correct = models.BooleanField(default=False)
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{'✓' if self.is_correct else '✗'} {self.option_text[:40]}"


class CodingQuestion(models.Model):
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name='coding_questions')
    title = models.CharField(max_length=200)
    description = models.TextField()
    input_format = models.TextField(blank=True)
    output_format = models.TextField(blank=True)
    constraints = models.TextField(blank=True)
    starter_code = models.TextField(blank=True, default='# Write your solution here\n')
    difficulty = models.CharField(max_length=15, choices=DIFFICULTY_CHOICES, default='basic')
    hints = models.TextField(blank=True)
    solution_code = models.TextField(blank=True)
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['difficulty', 'order']

    def __str__(self):
        return f"[Code:{self.difficulty}] {self.title}"


class CodingTestCase(models.Model):
    question = models.ForeignKey(CodingQuestion, on_delete=models.CASCADE, related_name='test_cases')
    input_data = models.TextField()
    expected_output = models.TextField()
    is_hidden = models.BooleanField(default=False)
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"TC#{self.order} — {'Hidden' if self.is_hidden else 'Visible'}"


class TheoryQuestion(models.Model):
    MARKS_CHOICES = [(2, '2 Marks'), (4, '4 Marks'), (8, '8 Marks')]

    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name='theory_questions')
    question_text = models.TextField()
    answer_text = models.TextField()
    marks = models.IntegerField(choices=MARKS_CHOICES, default=2)
    difficulty = models.CharField(max_length=15, choices=DIFFICULTY_CHOICES, default='basic')
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['difficulty', 'order']

    def __str__(self):
        return f"[Theory:{self.marks}M] {self.question_text[:60]}"
