from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .models import UserProgress, UserMCQAttempt, UserCodingAttempt, UserBadge, DailyStreak
from subjects.models import Subject, Topic
from accounts.models import UserProfile
from django.utils import timezone
from django.db.models import Count


@login_required
def dashboard(request):
    user = request.user
    profile, _ = UserProfile.objects.get_or_create(user=user)

    subjects = Subject.objects.filter(is_active=True)
    subject_stats = []
    for subj in subjects:
        total     = subj.topics.filter(is_active=True).count()
        completed = UserProgress.objects.filter(user=user, topic__subject=subj, is_completed=True).count()
        pct       = round((completed / total) * 100) if total else 0
        subject_stats.append({'subject': subj, 'completed': completed, 'total': total, 'percent': pct})

    total_topics     = Topic.objects.filter(is_active=True).count()
    topics_completed = UserProgress.objects.filter(user=user, is_completed=True).count()
    mcqs_attempted   = UserMCQAttempt.objects.filter(user=user).count()
    mcqs_correct     = UserMCQAttempt.objects.filter(user=user, is_correct=True).count()
    coding_solved    = UserCodingAttempt.objects.filter(user=user, status='accepted').values('question').distinct().count()
    mcq_accuracy     = round((mcqs_correct / mcqs_attempted) * 100) if mcqs_attempted else 0

    # Recommended next topic
    completed_topic_ids = UserProgress.objects.filter(user=user, is_completed=True).values_list('topic_id', flat=True)
    next_topic = Topic.objects.filter(is_active=True).exclude(id__in=completed_topic_ids).order_by('subject__order', 'order').first()

    # Recent activity
    recent_mcqs   = UserMCQAttempt.objects.filter(user=user).select_related('question__topic').order_by('-attempted_at')[:5]
    recent_coding = UserCodingAttempt.objects.filter(user=user).select_related('question__topic').order_by('-attempted_at')[:5]

    # Streak calendar (last 7 days)
    today = timezone.now().date()
    streak_days = []
    for i in range(6, -1, -1):
        day = today - timezone.timedelta(days=i)
        active = DailyStreak.objects.filter(user=user, date=day).exists()
        streak_days.append({'date': day, 'active': active})

    badges = UserBadge.objects.filter(user=user).select_related('badge')[:6]

    return render(request, 'dashboard/dashboard.html', {
        'profile': profile,
        'subject_stats': subject_stats,
        'total_topics': total_topics,
        'topics_completed': topics_completed,
        'topics_percent': round((topics_completed / total_topics) * 100) if total_topics else 0,
        'mcqs_attempted': mcqs_attempted,
        'mcqs_correct': mcqs_correct,
        'mcq_accuracy': mcq_accuracy,
        'coding_solved': coding_solved,
        'next_topic': next_topic,
        'recent_mcqs': recent_mcqs,
        'recent_coding': recent_coding,
        'streak_days': streak_days,
        'badges': badges,
    })


@login_required
def analytics(request):
    user = request.user
    subjects = Subject.objects.filter(is_active=True)

    analytics_data = []
    for subj in subjects:
        topics    = subj.topics.filter(is_active=True)
        total     = topics.count()
        completed = UserProgress.objects.filter(user=user, topic__subject=subj, is_completed=True).count()

        topic_details = []
        for topic in topics:
            prog = UserProgress.objects.filter(user=user, topic=topic).first()
            mcq_attempts = UserMCQAttempt.objects.filter(user=user, question__topic=topic)
            mcq_correct  = mcq_attempts.filter(is_correct=True).count()
            mcq_total    = mcq_attempts.count()
            topic_details.append({
                'topic': topic,
                'is_completed': prog.is_completed if prog else False,
                'mcq_accuracy': round((mcq_correct / mcq_total) * 100) if mcq_total else 0,
                'mcq_solved': mcq_correct,
            })

        analytics_data.append({
            'subject': subj,
            'total': total,
            'completed': completed,
            'percent': round((completed / total) * 100) if total else 0,
            'topic_details': topic_details,
        })

    # Overall MCQ
    mcq_by_difficulty = {}
    for diff in ['basic', 'intermediate', 'advanced']:
        attempts = UserMCQAttempt.objects.filter(user=user, question__difficulty=diff)
        correct  = attempts.filter(is_correct=True).count()
        total    = attempts.count()
        mcq_by_difficulty[diff] = {
            'total': total,
            'correct': correct,
            'accuracy': round((correct / total) * 100) if total else 0,
        }

    return render(request, 'progress/analytics.html', {
        'analytics_data': analytics_data,
        'mcq_by_difficulty': mcq_by_difficulty,
    })


@login_required
def leaderboard(request):
    # Top 20 by XP
    profiles = UserProfile.objects.select_related('user').order_by('-xp_points')[:20]
    my_rank  = None
    for i, p in enumerate(profiles, 1):
        if p.user == request.user:
            my_rank = i
    return render(request, 'progress/leaderboard.html', {
        'profiles': profiles,
        'my_rank': my_rank,
    })
