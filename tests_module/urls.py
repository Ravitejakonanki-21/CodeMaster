from django.urls import path
from . import views

urlpatterns = [
    path('topic/<int:test_id>/',        views.topic_test,        name='topic_test'),
    path('topic/<int:test_id>/submit/', views.submit_topic_test, name='submit_topic_test'),
    path('mock/<int:test_id>/',         views.mock_test,         name='mock_test'),
    path('mock/<int:test_id>/submit/',  views.submit_mock_test,  name='submit_mock_test'),
    path('results/<int:attempt_id>/',   views.test_results,      name='test_results'),
]
