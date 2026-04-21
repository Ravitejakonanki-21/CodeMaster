from django.utils import timezone
from django.contrib.auth.models import User
from .models import UserBadge, Badge, DailyStreak
from accounts.models import UserProfile


def award_xp(user, points):
    profile, _ = UserProfile.objects.get_or_create(user=user)
    profile.xp_points += points
    profile.save(update_fields=['xp_points'])


def check_badges(user):
    from progress.models import UserProgress, UserMCQAttempt, UserCodingAttempt
    profile = getattr(user, 'profile', None)
    if not profile:
        return

    topics_done   = UserProgress.objects.filter(user=user, is_completed=True).count()
    mcqs_correct  = UserMCQAttempt.objects.filter(user=user, is_correct=True).count()
    coding_solved = UserCodingAttempt.objects.filter(user=user, status='accepted').values('question').distinct().count()
    streak        = profile.streak_days

    conditions = {
        'topics_completed': topics_done,
        'mcqs_correct':     mcqs_correct,
        'coding_solved':    coding_solved,
        'streak':           streak,
    }

    for badge in Badge.objects.all():
        if badge.condition_type in conditions:
            if conditions[badge.condition_type] >= badge.condition_value:
                UserBadge.objects.get_or_create(user=user, badge=badge)


def update_streak(user):
    today = timezone.now().date()
    profile, _ = UserProfile.objects.get_or_create(user=user)

    streak_today, created = DailyStreak.objects.get_or_create(user=user, date=today)
    if not created:
        streak_today.activities_count += 1
        streak_today.save()

    yesterday = today - timezone.timedelta(days=1)
    had_yesterday = DailyStreak.objects.filter(user=user, date=yesterday).exists()

    if created:
        if had_yesterday:
            profile.streak_days += 1
        else:
            profile.streak_days = 1

    profile.last_active = today
    profile.save(update_fields=['streak_days', 'last_active'])
