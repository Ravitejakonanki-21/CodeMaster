from django.urls import path
from . import views

# Main URLs (home lives here)
urlpatterns = [
    path('', views.home_view, name='home'),
    path('mark-complete/<int:topic_id>/', views.mark_topic_complete, name='mark_topic_complete'),
]
