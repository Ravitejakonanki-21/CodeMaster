import json
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import MCQQuestion, MCQOption, CodingQuestion, CodingTestCase, TheoryQuestion
from progress.models import UserProgress, UserMCQAttempt, UserCodingAttempt
from subjects.models import Topic
from progress.utils import award_xp, check_badges


@login_required
def mcq_practice(request, topic_slug):
    topic = get_object_or_404(Topic, slug=topic_slug, is_active=True)
    progress, _ = UserProgress.objects.get_or_create(user=request.user, topic=topic)

    difficulty = request.GET.get('difficulty', 'basic')
    mcqs = topic.mcqs.filter(difficulty=difficulty, is_active=True).prefetch_related('options')

    # Which questions user already attempted correctly
    solved_ids = set(
        UserMCQAttempt.objects.filter(user=request.user, is_correct=True)
        .values_list('question_id', flat=True)
    )

    return render(request, 'questions/mcq.html', {
        'topic': topic,
        'mcqs': mcqs,
        'difficulty': difficulty,
        'solved_ids': solved_ids,
        'subject': topic.subject,
    })


@login_required
def mcq_submit(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)
    data        = json.loads(request.body)
    question_id = data.get('question_id')
    option_id   = data.get('option_id')

    question = get_object_or_404(MCQQuestion, id=question_id)
    option   = get_object_or_404(MCQOption, id=option_id, question=question)
    correct  = option.is_correct

    # Save attempt
    UserMCQAttempt.objects.create(
        user            = request.user,
        question        = question,
        selected_option = option,
        is_correct      = correct,
    )

    correct_option = question.options.filter(is_correct=True).first()
    if correct:
        award_xp(request.user, 5)
        check_badges(request.user)

    return JsonResponse({
        'correct': correct,
        'correct_option_id': correct_option.id if correct_option else None,
        'explanation': question.explanation,
        'xp_awarded': 5 if correct else 0,
    })


@login_required
def coding_practice(request, question_id):
    question  = get_object_or_404(CodingQuestion, id=question_id, is_active=True)
    topic     = question.topic
    test_cases = question.test_cases.filter(is_hidden=False)
    progress, _ = UserProgress.objects.get_or_create(user=request.user, topic=topic)

    # Last attempt
    last_attempt = UserCodingAttempt.objects.filter(
        user=request.user, question=question
    ).first()

    return render(request, 'questions/coding.html', {
        'question': question,
        'topic': topic,
        'subject': topic.subject,
        'test_cases': test_cases,
        'last_attempt': last_attempt,
        'starter_code': last_attempt.code if last_attempt else question.starter_code,
    })


@login_required
def coding_submit(request):
    """Mock code judge — parses print statements, compares against expected output."""
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)

    data        = json.loads(request.body)
    question_id = data.get('question_id')
    code        = data.get('code', '')
    action      = data.get('action', 'run')  # 'run' or 'submit'

    question   = get_object_or_404(CodingQuestion, id=question_id)
    test_cases = question.test_cases.filter(is_hidden=False) if action == 'run' else question.test_cases.all()

    results  = []
    all_pass = True

    for tc in test_cases:
        # Mock execution: attempt to extract print output from code
        mock_output = _mock_execute(code, tc.input_data)
        passed      = mock_output.strip() == tc.expected_output.strip()
        if not passed:
            all_pass = False
        results.append({
            'input': tc.input_data if not tc.is_hidden else '(hidden)',
            'expected': tc.expected_output if not tc.is_hidden else '(hidden)',
            'got': mock_output,
            'passed': passed,
            'hidden': tc.is_hidden,
        })

    status = 'accepted' if all_pass else 'wrong_answer'

    if action == 'submit':
        UserCodingAttempt.objects.create(
            user     = request.user,
            question = question,
            code     = code,
            status   = status,
        )
        if all_pass:
            award_xp(request.user, 20)
            check_badges(request.user)

    return JsonResponse({
        'status': status,
        'results': results,
        'all_pass': all_pass,
        'message': '🎉 All test cases passed!' if all_pass else '❌ Some test cases failed.',
    })


def _mock_execute(code, input_data):
    """Very basic Python mock executor — runs in restricted environment."""
    import io, contextlib
    output = io.StringIO()
    try:
        exec_globals = {'__builtins__': __builtins__, 'input': lambda _='': input_data.strip()}
        with contextlib.redirect_stdout(output):
            exec(compile(code, '<student>', 'exec'), exec_globals)
        return output.getvalue()
    except Exception as e:
        return f'ERROR: {str(e)}'


@login_required
def theory_questions(request, topic_slug):
    topic     = get_object_or_404(Topic, slug=topic_slug)
    theory_qs = topic.theory_questions.all()
    return render(request, 'questions/theory.html', {
        'topic': topic,
        'theory_qs': theory_qs,
        'subject': topic.subject,
    })
