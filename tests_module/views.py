import json
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils import timezone
from .models import TopicTest, MockTest, TestAttempt
from questions.models import MCQQuestion


@login_required
def topic_test(request, test_id):
    test  = get_object_or_404(TopicTest, id=test_id, is_active=True)
    mcqs  = test.mcq_questions.prefetch_related('options').all()
    return render(request, 'tests_module/topic_test.html', {
        'test': test,
        'mcqs': mcqs,
        'time_limit': test.time_limit_minutes * 60,   # in seconds
        'subject': test.topic.subject,
    })


@login_required
def submit_topic_test(request, test_id):
    if request.method != 'POST':
        return redirect('topic_test', test_id=test_id)
    test = get_object_or_404(TopicTest, id=test_id)
    mcqs = test.mcq_questions.all()

    answers     = {}
    correct_cnt = 0
    total       = mcqs.count()

    for mcq in mcqs:
        selected_id = request.POST.get(f'q_{mcq.id}')
        answers[str(mcq.id)] = int(selected_id) if selected_id else None
        if selected_id:
            option = mcq.options.filter(id=selected_id).first()
            if option and option.is_correct:
                correct_cnt += 1

    score_pct = round((correct_cnt / total) * 100) if total else 0
    passed    = score_pct >= test.pass_score_percent

    attempt = TestAttempt.objects.create(
        user             = request.user,
        test_type        = 'topic',
        topic_test       = test,
        score            = score_pct,
        total_questions  = total,
        correct_answers  = correct_cnt,
        passed           = passed,
        answers_json     = answers,
    )

    return redirect('test_results', attempt_id=attempt.id)


@login_required
def mock_test(request, test_id):
    test = get_object_or_404(MockTest, id=test_id, is_active=True)
    mcqs = test.mcq_questions.prefetch_related('options').all()
    return render(request, 'tests_module/mock_test.html', {
        'test': test,
        'mcqs': mcqs,
        'time_limit': test.time_limit_minutes * 60,
    })


@login_required
def submit_mock_test(request, test_id):
    if request.method != 'POST':
        return redirect('mock_test', test_id=test_id)
    test     = get_object_or_404(MockTest, id=test_id)
    mcqs     = test.mcq_questions.all()
    answers  = {}
    correct_cnt = 0
    total       = mcqs.count()
    for mcq in mcqs:
        selected_id = request.POST.get(f'q_{mcq.id}')
        answers[str(mcq.id)] = int(selected_id) if selected_id else None
        if selected_id:
            option = mcq.options.filter(id=selected_id).first()
            if option and option.is_correct:
                correct_cnt += 1
    score_pct = round((correct_cnt / total) * 100) if total else 0
    passed    = score_pct >= test.pass_score_percent
    attempt = TestAttempt.objects.create(
        user=request.user, test_type='mock', mock_test=test,
        score=score_pct, total_questions=total, correct_answers=correct_cnt,
        passed=passed, answers_json=answers,
    )
    return redirect('test_results', attempt_id=attempt.id)


@login_required
def test_results(request, attempt_id):
    attempt = get_object_or_404(TestAttempt, id=attempt_id, user=request.user)
    mcqs    = []
    if attempt.test_type == 'topic' and attempt.topic_test:
        mcqs = attempt.topic_test.mcq_questions.prefetch_related('options').all()
    elif attempt.test_type == 'mock' and attempt.mock_test:
        mcqs = attempt.mock_test.mcq_questions.prefetch_related('options').all()

    results = []
    for mcq in mcqs:
        selected_id = attempt.answers_json.get(str(mcq.id))
        correct_opt = mcq.options.filter(is_correct=True).first()
        selected_opt = mcq.options.filter(id=selected_id).first() if selected_id else None
        results.append({
            'mcq': mcq,
            'selected': selected_opt,
            'correct': correct_opt,
            'is_correct': selected_opt and selected_opt.is_correct,
        })

    return render(request, 'tests_module/results.html', {
        'attempt': attempt,
        'results': results,
    })
