from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import timedelta
from .models import Subject, Chapter, Question, TestAttempt, UserWeakArea
import random 

# Helper functions
def calculate_streak(user):
    streak = 0
    today = timezone.now().date()
    current_date = today
    while True:
        if TestAttempt.objects.filter(user=user, date_taken__date=current_date).exists():
            streak += 1
            current_date -= timedelta(days=1)
        else:
            break
    return streak

def generate_heatmap(user, days=7):
    today = timezone.now().date()
    heatmap_data = []
    for i in range(days-1, -1, -1):
        date = today - timedelta(days=i)
        attempt_count = TestAttempt.objects.filter(
            user=user,
            date_taken__date=date
        ).count()
        intensity = 0.1 + (min(attempt_count, 5) / 5 * 0.9)
        heatmap_data.append({
            'date': date,
            'count': attempt_count,
            'intensity': intensity
        })
    return heatmap_data

# Views
def home(request):
    return render(request, 'ecat_app/home.html')

@login_required
def subject_list(request):
    subjects = Subject.objects.all().order_by('name')
    return render(request, 'ecat_app/subject_list.html', {'subjects': subjects})

@login_required
def chapter_list(request, subject_id):
    subject = get_object_or_404(Subject, pk=subject_id)
    chapters = Chapter.objects.filter(subject=subject)
    return render(request, 'ecat_app/chapter_list.html', {
        'subject': subject,
        'chapters': chapters
    })

@login_required
def chapter_test(request, chapter_id):
    chapter = get_object_or_404(Chapter, pk=chapter_id)
    questions = list(Question.objects.filter(chapter=chapter))
    
    if request.method == 'POST':
        score = 0
        total = len(questions)
        time_taken = int(request.POST.get('time_taken', 0))
        
        for question in questions:
            user_answer = request.POST.get(f'question_{question.id}')
            if user_answer and int(user_answer) == question.correct_option:
                score += 1
        
        TestAttempt.objects.create(
            user=request.user,
            chapter=chapter,
            score=score,
            time_taken=time_taken
        )
        
        return render(request, 'ecat_app/test_result.html', {
            'chapter': chapter,
            'score': score,
            'total': total,
            'percentage': (score/total)*100,
            'time_taken': time_taken
        })
    
    return render(request, 'ecat_app/chapter_test.html', {
        'chapter': chapter,
        'questions': questions
    })

@login_required
def mock_test(request):
    # Get all questions and shuffle them
    questions = list(Question.objects.all())
    random.shuffle(questions)
    
    if request.method == 'POST':
        score = 0
        total = len(questions)
        time_taken = int(request.POST.get('time_taken', 0))
        
        # Calculate score
        for question in questions:
            user_answer = request.POST.get(f'question_{question.id}')
            if user_answer and int(user_answer) == question.correct_option:
                score += 1
        
        # Save test attempt
        TestAttempt.objects.create(
            user=request.user,
            is_mock_test=True,
            score=score,
            time_taken=time_taken
        )
        
        return render(request, 'ecat_app/test_result.html', {
            'score': score,
            'total': total,
            'percentage': (score/total)*100,
            'time_taken': time_taken,
            'is_mock': True
        })
    
    # For GET requests, show 20 random questions
    return render(request, 'ecat_app/mock_test.html', {
        'questions': questions[:20]  # Show first 20 questions after shuffling
    })

@login_required
def dashboard(request):
    # Basic attempt data
    test_attempts = TestAttempt.objects.filter(user=request.user).select_related('chapter').order_by('-date_taken')[:5]
    weak_areas = UserWeakArea.objects.filter(user=request.user).select_related('chapter').order_by('-weakness_level')[:3]
    
    # Statistics
    total_attempts = TestAttempt.objects.filter(user=request.user).count()
    mock_attempts = TestAttempt.objects.filter(user=request.user, is_mock_test=True).count()
    chapter_attempts = total_attempts - mock_attempts
    
    # Dashboard-specific features
    streak = calculate_streak(request.user)
    heatmap_data = generate_heatmap(request.user)
    
    context = {
        'test_attempts': test_attempts,
        'weak_areas': weak_areas,
        'total_attempts': total_attempts,
        'mock_attempts': mock_attempts,
        'chapter_attempts': chapter_attempts,
        'current_streak': streak,
        'last_practice_date': TestAttempt.objects.filter(user=request.user).latest('date_taken').date_taken if streak > 0 else None,
        'activity_heatmap': heatmap_data,
    }
    
    return render(request, 'ecat_app/dashboard.html', context)