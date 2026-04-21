from django.contrib import admin
from .models import MCQQuestion, MCQOption, CodingQuestion, CodingTestCase, TheoryQuestion


class MCQOptionInline(admin.TabularInline):
    model = MCQOption
    extra = 4
    max_num = 4
    fields = ['option_text', 'is_correct', 'order']


class CodingTestCaseInline(admin.TabularInline):
    model = CodingTestCase
    extra = 2
    fields = ['input_data', 'expected_output', 'is_hidden', 'order']


@admin.register(MCQQuestion)
class MCQQuestionAdmin(admin.ModelAdmin):
    list_display  = ['question_short', 'topic', 'difficulty', 'is_active']
    list_filter   = ['difficulty', 'topic__subject', 'is_active']
    search_fields = ['question_text', 'topic__name']
    list_editable = ['difficulty', 'is_active']
    inlines = [MCQOptionInline]

    def question_short(self, obj):
        return obj.question_text[:70]
    question_short.short_description = 'Question'


@admin.register(CodingQuestion)
class CodingQuestionAdmin(admin.ModelAdmin):
    list_display  = ['title', 'topic', 'difficulty', 'is_active']
    list_filter   = ['difficulty', 'topic__subject', 'is_active']
    search_fields = ['title', 'topic__name']
    list_editable = ['difficulty', 'is_active']
    inlines = [CodingTestCaseInline]


@admin.register(TheoryQuestion)
class TheoryQuestionAdmin(admin.ModelAdmin):
    list_display  = ['question_short', 'topic', 'difficulty', 'marks']
    list_filter   = ['difficulty', 'marks', 'topic__subject']
    search_fields = ['question_text', 'topic__name']

    def question_short(self, obj):
        return obj.question_text[:70]
    question_short.short_description = 'Question'


@admin.register(MCQOption)
class MCQOptionAdmin(admin.ModelAdmin):
    list_display = ['option_text', 'question', 'is_correct']
    list_filter  = ['is_correct']
