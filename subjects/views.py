from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import Subject, Topic, TopicContent
from progress.models import UserProgress
from questions.models import MCQQuestion, CodingQuestion, TheoryQuestion


def home_view(request):
    subjects = Subject.objects.filter(is_active=True)
    return render(request, 'home.html', {'subjects': subjects})


@login_required
def subjects_list(request):
    subjects = Subject.objects.filter(is_active=True)
    subject_data = []
    for subj in subjects:
        total = subj.topics.filter(is_active=True).count()
        completed = 0
        if request.user.is_authenticated:
            completed = UserProgress.objects.filter(
                user=request.user, topic__subject=subj, is_completed=True
            ).count()
        pct = round((completed / total) * 100) if total else 0
        subject_data.append({
            'subject': subj,
            'total_topics': total,
            'completed_topics': completed,
            'percent': pct,
        })
    return render(request, 'subjects/subjects.html', {'subject_data': subject_data})


@login_required
def topic_list(request, subject_slug):
    subject = get_object_or_404(Subject, slug=subject_slug, is_active=True)
    topics  = subject.topics.filter(is_active=True).order_by('order')

    topic_data = []
    for i, topic in enumerate(topics):
        progress, _ = UserProgress.objects.get_or_create(user=request.user, topic=topic)
        mcq_count    = topic.mcqs.filter(is_active=True).count()
        coding_count = topic.coding_questions.filter(is_active=True).count()
        # Lock logic: first topic always unlocked; rest unlock after prev complete
        is_locked = False
        if i > 0:
            prev_progress = UserProgress.objects.filter(
                user=request.user, topic=topics[i - 1]
            ).first()
            is_locked = not (prev_progress and prev_progress.is_completed)
        topic_data.append({
            'topic': topic,
            'progress': progress,
            'mcq_count': mcq_count,
            'coding_count': coding_count,
            'is_locked': is_locked,
        })

    total     = len(topic_data)
    completed = sum(1 for t in topic_data if t['progress'].is_completed)
    pct       = round((completed / total) * 100) if total else 0

    return render(request, 'subjects/topic_list.html', {
        'subject': subject,
        'topic_data': topic_data,
        'completed': completed,
        'total': total,
        'percent': pct,
    })


@login_required
def topic_detail(request, subject_slug, topic_slug):
    subject = get_object_or_404(Subject, slug=subject_slug)
    topic   = get_object_or_404(Topic, slug=topic_slug, subject=subject, is_active=True)
    content = getattr(topic, 'content', None)
    progress, _ = UserProgress.objects.get_or_create(user=request.user, topic=topic)

    # Questions by difficulty
    basic_mcqs        = topic.mcqs.filter(difficulty='basic', is_active=True)
    intermediate_mcqs = topic.mcqs.filter(difficulty='intermediate', is_active=True)
    advanced_mcqs     = topic.mcqs.filter(difficulty='advanced', is_active=True)

    basic_coding        = topic.coding_questions.filter(difficulty='basic', is_active=True)
    intermediate_coding = topic.coding_questions.filter(difficulty='intermediate', is_active=True)
    advanced_coding     = topic.coding_questions.filter(difficulty='advanced', is_active=True)

    theory_qs = topic.theory_questions.all()

    # Mark as read (theory)
    if request.method == 'POST' and request.POST.get('action') == 'mark_theory_read':
        progress.theory_read = True
        progress.save()
        from progress.utils import award_xp
        award_xp(request.user, 5)

    return render(request, 'subjects/topic_detail.html', {
        'subject': subject,
        'topic': topic,
        'content': content,
        'progress': progress,
        'basic_mcqs': basic_mcqs,
        'intermediate_mcqs': intermediate_mcqs,
        'advanced_mcqs': advanced_mcqs,
        'basic_coding': basic_coding,
        'intermediate_coding': intermediate_coding,
        'advanced_coding': advanced_coding,
        'theory_qs': theory_qs,
    })


@login_required
def mark_topic_complete(request, topic_id):
    topic    = get_object_or_404(Topic, id=topic_id)
    progress, _ = UserProgress.objects.get_or_create(user=request.user, topic=topic)
    if not progress.is_completed:
        progress.is_completed  = True
        progress.completed_at  = timezone.now()
        progress.save()
        from progress.utils import award_xp, check_badges, update_streak
        award_xp(request.user, 50)
        check_badges(request.user)
        update_streak(request.user)
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        from django.http import JsonResponse
        return JsonResponse({'status': 'ok', 'message': 'Topic marked as completed!'})
    return redirect('topic_detail', subject_slug=topic.subject.slug, topic_slug=topic.slug)
