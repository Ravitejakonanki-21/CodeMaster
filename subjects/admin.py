from django.contrib import admin
from .models import Subject, Topic, TopicContent


class TopicInline(admin.TabularInline):
    model = Topic
    extra = 1
    fields = ['name', 'slug', 'order', 'estimated_minutes', 'is_active']
    prepopulated_fields = {'slug': ('name',)}


class TopicContentInline(admin.StackedInline):
    model = TopicContent
    can_delete = False
    fields = ['theory_html', 'syntax_examples', 'key_points', 'resources']


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display  = ['name', 'slug', 'icon', 'color', 'order', 'is_active', 'get_topic_count']
    list_editable = ['order', 'is_active']
    prepopulated_fields = {'slug': ('name',)}
    inlines = [TopicInline]

    def get_topic_count(self, obj):
        return obj.get_topic_count()
    get_topic_count.short_description = 'Topics'


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display  = ['name', 'subject', 'order', 'estimated_minutes', 'is_active']
    list_filter   = ['subject', 'is_active']
    search_fields = ['name', 'subject__name']
    list_editable = ['order', 'is_active']
    prepopulated_fields = {'slug': ('name',)}
    inlines = [TopicContentInline]


@admin.register(TopicContent)
class TopicContentAdmin(admin.ModelAdmin):
    list_display = ['topic', 'updated_at']
    search_fields = ['topic__name']
