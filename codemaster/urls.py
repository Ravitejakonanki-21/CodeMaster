from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('subjects.urls')),          # home at /
    path('accounts/', include('accounts.urls')),
    path('dashboard/', include('progress.urls')),
    path('subjects/', include('subjects.urls_subjects')),
    path('questions/', include('questions.urls')),
    path('tests/', include('tests_module.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
