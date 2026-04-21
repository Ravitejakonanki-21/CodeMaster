from django.contrib import admin
from .models import UserProgress, UserMCQAttempt, UserCodingAttempt, Badge, UserBadge, DailyStreak


@admin.register(UserProgress)
class UserProgressAdmin(admin.ModelAdmin):
    list_display  = ['user', 'topic', 'is_completed', 'basic_done', 'intermediate_done', 'advanced_done']
    list_filter   = ['is_completed', 'topic__subject']
    search_fields = ['user__username', 'topic__name']


@admin.register(UserMCQAttempt)
class MCQAttemptAdmin(admin.ModelAdmin):
    list_display  = ['user', 'question', 'is_correct', 'attempted_at']
    list_filter   = ['is_correct']
    search_fields = ['user__username']


@admin.register(UserCodingAttempt)
class CodingAttemptAdmin(admin.ModelAdmin):
    list_display  = ['user', 'question', 'status', 'attempted_at']
    list_filter   = ['status']
    search_fields = ['user__username', 'question__title']


@admin.register(Badge)
class BadgeAdmin(admin.ModelAdmin):
    list_display = ['icon', 'name', 'condition_type', 'condition_value']


@admin.register(UserBadge)
class UserBadgeAdmin(admin.ModelAdmin):
    list_display = ['user', 'badge', 'earned_at']
