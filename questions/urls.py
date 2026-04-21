from django.urls import path
from . import views

urlpatterns = [
    path('mcq/<slug:topic_slug>/',    views.mcq_practice,    name='mcq_practice'),
    path('mcq/submit/',               views.mcq_submit,      name='mcq_submit'),
    path('coding/<int:question_id>/', views.coding_practice, name='coding_practice'),
    path('coding/submit/',            views.coding_submit,   name='coding_submit'),
    path('theory/<slug:topic_slug>/', views.theory_questions, name='theory_questions'),
]
