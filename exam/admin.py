from django.contrib import admin
from .models import Question, Attempt, AttemptAnswer

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('id', 'short_text', 'correct_option')
    search_fields = ('text', 'option_a', 'option_b', 'option_c', 'option_d')
    list_filter = ('correct_option',)

    def short_text(self, obj):
        return (obj.text[:80] + '…') if len(obj.text) > 80 else obj.text

@admin.register(Attempt)
class AttemptAdmin(admin.ModelAdmin):
    list_display = ('id', 'created_at', 'correct_count', 'total_questions', 'percent', 'duration_seconds')
    readonly_fields = ('id', 'created_at', 'correct_count', 'total_questions', 'percent', 'duration_seconds')

@admin.register(AttemptAnswer)
class AttemptAnswerAdmin(admin.ModelAdmin):
    list_display = ('attempt', 'question', 'chosen_option', 'is_correct')
    search_fields = ('question__text',)
