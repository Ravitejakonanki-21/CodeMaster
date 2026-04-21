from django.urls import path
from . import views

urlpatterns = [
    path('', views.subjects_list, name='subjects_list'),
    path('<slug:subject_slug>/', views.topic_list, name='topic_list'),
    path('<slug:subject_slug>/<slug:topic_slug>/', views.topic_detail, name='topic_detail'),
]
