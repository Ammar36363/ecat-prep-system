from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('subjects/', views.subject_list, name='subject_list'),
    path('subjects/<int:subject_id>/', views.chapter_list, name='chapter_list'),
    path('chapter/<int:chapter_id>/test/', views.chapter_test, name='chapter_test'),
    path('mock-test/', views.mock_test, name='mock_test'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('accounts/profile/', views.dashboard, name='profile'),
]
