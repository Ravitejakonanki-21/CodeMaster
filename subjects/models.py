from django.db import models
from django.utils.text import slugify


class Subject(models.Model):
    ICON_CHOICES = [
        ('python', 'Python'),
        ('dsa', 'DSA'),
        ('sql', 'SQL'),
        ('django', 'Django'),
        ('aptitude', 'Aptitude'),
        ('webdev', 'Web Development'),
    ]
    COLOR_CHOICES = [
        ('#3776AB', 'Python Blue'),
        ('#FF6B35', 'DSA Orange'),
        ('#00758F', 'SQL Teal'),
        ('#092E20', 'Django Green'),
        ('#6C63FF', 'Aptitude Purple'),
        ('#E91E63', 'WebDev Pink'),
    ]

    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    icon = models.CharField(max_length=20, choices=ICON_CHOICES, default='python')
    description = models.TextField()
    color = models.CharField(max_length=10, default='#3776AB')
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_topic_count(self):
        return self.topics.filter(is_active=True).count()


class Topic(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='topics')
    name = models.CharField(max_length=200)
    slug = models.SlugField()
    description = models.TextField(blank=True)
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    estimated_minutes = models.IntegerField(default=30)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order']
        unique_together = ['subject', 'slug']

    def __str__(self):
        return f"{self.subject.name} — {self.name}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class TopicContent(models.Model):
    topic = models.OneToOneField(Topic, on_delete=models.CASCADE, related_name='content')
    theory_html = models.TextField(help_text='Main theory/notes content (HTML allowed)')
    syntax_examples = models.TextField(help_text='Code syntax examples')
    key_points = models.TextField(blank=True, help_text='Bullet points of key takeaways')
    resources = models.TextField(blank=True, help_text='External links / references')
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Content: {self.topic.name}"
