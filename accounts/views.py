from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from .forms import SignupForm, ProfileUpdateForm
from .models import UserProfile
from progress.models import UserProgress, UserMCQAttempt, UserCodingAttempt, UserBadge
from subjects.models import Subject


def signup_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome to CodeMaster Academy, {user.first_name or user.username}! 🎉')
            return redirect('dashboard')
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        form = SignupForm()
    return render(request, 'accounts/signup.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            next_url = request.GET.get('next', 'dashboard')
            messages.success(request, f'Welcome back, {user.first_name or user.username}! 👋')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'accounts/login.html', {})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('home')


@login_required
def profile_view(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    subjects = Subject.objects.filter(is_active=True)

    subject_progress = []
    for subj in subjects:
        total_topics = subj.topics.filter(is_active=True).count()
        if total_topics == 0:
            continue
        completed = UserProgress.objects.filter(
            user=request.user, topic__subject=subj, is_completed=True
        ).count()
        pct = round((completed / total_topics) * 100) if total_topics else 0
        subject_progress.append({
            'subject': subj,
            'completed': completed,
            'total': total_topics,
            'percent': pct
        })

    total_mcqs  = UserMCQAttempt.objects.filter(user=request.user).count()
    correct_mcqs = UserMCQAttempt.objects.filter(user=request.user, is_correct=True).count()
    coding_solved = UserCodingAttempt.objects.filter(user=request.user, status='accepted').values('question').distinct().count()
    badges = UserBadge.objects.filter(user=request.user).select_related('badge')

    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            # Update User model fields too
            request.user.first_name = request.POST.get('first_name', request.user.first_name)
            request.user.last_name  = request.POST.get('last_name', request.user.last_name)
            request.user.email      = request.POST.get('email', request.user.email)
            request.user.save()
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        form = ProfileUpdateForm(instance=profile)

    return render(request, 'accounts/profile.html', {
        'profile': profile,
        'form': form,
        'subject_progress': subject_progress,
        'total_mcqs': total_mcqs,
        'correct_mcqs': correct_mcqs,
        'coding_solved': coding_solved,
        'badges': badges,
    })
