from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    ROLE_CHOICES = [('student', 'Student'), ('admin', 'Admin')]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    bio = models.TextField(blank=True)
    xp_points = models.IntegerField(default=0)
    streak_days = models.IntegerField(default=0)
    last_active = models.DateField(null=True, blank=True)
    github_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    joined_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} — {self.role}"

    @property
    def avatar_url(self):
        if self.avatar:
            return self.avatar.url
        return '/static/img/default_avatar.png'

    def get_rank(self):
        if self.xp_points < 100:
            return 'Beginner'
        elif self.xp_points < 500:
            return 'Explorer'
        elif self.xp_points < 1000:
            return 'Practitioner'
        elif self.xp_points < 3000:
            return 'Expert'
        else:
            return 'Master'
