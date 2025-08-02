from django.db import models
from django.contrib.auth.models import User

class Subject(models.Model):
    name = models.CharField(max_length=100)
    
    def __str__(self):
        return self.name

class Chapter(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.subject.name} - {self.name}"

class Question(models.Model):
    DIFFICULTY_CHOICES = [
        ('E', 'Easy'),
        ('M', 'Medium'),
        ('H', 'Hard'),
    ]
    
    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE)
    text = models.TextField()
    option1 = models.CharField(max_length=200)
    option2 = models.CharField(max_length=200)
    option3 = models.CharField(max_length=200)
    option4 = models.CharField(max_length=200)
    correct_option = models.PositiveSmallIntegerField(choices=[(1, 'Option 1'), (2, 'Option 2'), (3, 'Option 3'), (4, 'Option 4')])
    difficulty = models.CharField(max_length=1, choices=DIFFICULTY_CHOICES)
    explanation = models.TextField(blank=True)
    
    def __str__(self):
        return self.text[:50] + "..." if len(self.text) > 50 else self.text

class TestAttempt(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    chapter = models.ForeignKey(Chapter, on_delete=models.SET_NULL, null=True, blank=True)
    is_mock_test = models.BooleanField(default=False)
    date_taken = models.DateTimeField(auto_now_add=True)
    score = models.PositiveIntegerField()
    time_taken = models.PositiveIntegerField(help_text="Time taken in seconds")
    
    def __str__(self):
        return f"{self.user.username}'s attempt on {self.chapter.name if self.chapter else 'Mock Test'}"

class UserWeakArea(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE)
    weakness_level = models.PositiveSmallIntegerField(default=1)
    last_updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ('user', 'chapter')
    
    def __str__(self):
        return f"{self.user.username}'s weak area: {self.chapter.name}"
