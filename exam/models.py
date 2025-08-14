import uuid
from django.db import models

class Question(models.Model):
    OPTION_CHOICES = [('A','A'),('B','B'),('C','C'),('D','D')]

    text = models.TextField("Savol matni")
    option_a = models.CharField("A", max_length=255)
    option_b = models.CharField("B", max_length=255)
    option_c = models.CharField("C", max_length=255)
    option_d = models.CharField("D", max_length=255)
    correct_option = models.CharField("To'g'ri javob", max_length=1, choices=OPTION_CHOICES)

    def __str__(self):
        return self.text[:60]


class Attempt(models.Model):
    """ Bitta test urinishini saqlaydi """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    total_questions = models.PositiveIntegerField(default=0)
    correct_count = models.PositiveIntegerField(default=0)
    percent = models.FloatField(default=0.0)
    duration_seconds = models.PositiveIntegerField(default=0)  # foydali metrika

    def __str__(self):
        return f"Attempt {self.id} ({self.correct_count}/{self.total_questions})"


class AttemptAnswer(models.Model):
    attempt = models.ForeignKey(Attempt, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    chosen_option = models.CharField(max_length=1, choices=Question.OPTION_CHOICES, blank=True)
    is_correct = models.BooleanField(default=False)

    class Meta:
        unique_together = ('attempt', 'question')
