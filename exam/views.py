import json
import math
import time
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_http_methods
from .models import Question, Attempt, AttemptAnswer
from .forms import build_submit_form

TEST_DURATION_SECONDS = 10 * 60  # 10 daqiqa

def _now_ts():
    return int(time.time())

def start_view(request):
    """
    Start sahifasi – qoidalar, 'Testni boshlash' tugmasi.
    Agar oldingi session bor bo'lsa, yangidan boshlash imkoniyati.
    """
    return render(request, 'start.html')


@require_http_methods(["POST"])
def start_test(request):
    """
    Testni boshlaydi: savollarni tasodifiy tartibda tanlab, sessionga saqlaydi.
    """
    # Nechta savol? (xohlasang bu yerni 40/20 ga o'zgartirishing mumkin)
    total = Question.objects.count()
    if total == 0:
        return render(request, 'start.html', {'error': "Hali savollar kiritilmagan."})

    # Hammasini shuffle qilib sessionga saqlaymiz
    ids = list(Question.objects.values_list('id', flat=True))
    import random; random.shuffle(ids)

    request.session['exam_question_ids'] = ids  # tartib saqlanadi
    request.session['exam_started_at'] = _now_ts()
    request.session['exam_duration'] = TEST_DURATION_SECONDS

    return redirect('exam:test')


def test_view(request):
    """
    Savollarni ko'rsatadi va 10 daqiqalik taymer bilan form.
    Server tomonda ham vaqt tekshiriladi (submit paytida).
    """
    ids = request.session.get('exam_question_ids')
    started_at = request.session.get('exam_started_at')
    duration = request.session.get('exam_duration', TEST_DURATION_SECONDS)

    if not ids or not started_at:
        return redirect('exam:start')

    elapsed = _now_ts() - int(started_at)
    remaining = max(0, int(duration) - elapsed)

    # Savollarni session tartibida olib kelamiz
    questions = list(Question.objects.filter(id__in=ids))
    # queryset order-by id__in tartibini saqlamaydi; tartibni qo'lda tekislaymiz:
    q_map = {q.id: q for q in questions}
    questions = [q_map[qid] for qid in ids if qid in q_map]

    FormClass = build_submit_form(questions)
    form = FormClass()

    return render(request, 'test.html', {
        'form': form,
        'questions': questions,
        'remaining': remaining,
        'duration': duration,
    })


@require_http_methods(["POST"])
def submit_test(request):
    """
    Javoblarni qabul qiladi, vaqt tugagan bo'lsa ham server tekshiradi.
    Natijani Attempt sifatida saqlaydi va result sahifasiga yo'naltiradi.
    """
    ids = request.session.get('exam_question_ids')
    started_at = request.session.get('exam_started_at')
    duration = request.session.get('exam_duration', TEST_DURATION_SECONDS)

    if not ids or not started_at:
        return redirect('exam:start')

    # server-side time check
    elapsed = _now_ts() - int(started_at)
    time_over = elapsed > int(duration)

    # Savollar
    questions = list(Question.objects.filter(id__in=ids))
    q_map = {q.id: q for q in questions}
    questions = [q_map[qid] for qid in ids if qid in q_map]

    # Foydalanuvchi yuborgan javoblar
    chosen = {}
    for q in questions:
        key = f"q_{q.id}"
        val = request.POST.get(key, '')  # '' => tanlanmagan
        chosen[q.id] = val

    # Hisoblash
    attempt = Attempt.objects.create(
        total_questions=len(questions),
        duration_seconds=min(elapsed, int(duration))
    )

    correct = 0
    bulk = []
    for q in questions:
        user_opt = chosen.get(q.id, '')
        is_ok = (user_opt == q.correct_option) and not time_over  # vaqt tugaganidan keyin kelganlar ham noto'g'ri
        if is_ok:
            correct += 1
        bulk.append(AttemptAnswer(
            attempt=attempt,
            question=q,
            chosen_option=user_opt or '',
            is_correct=is_ok
        ))
    AttemptAnswer.objects.bulk_create(bulk)

    percent = (correct / len(questions) * 100.0) if questions else 0.0
    attempt.correct_count = correct
    attempt.percent = round(percent, 2)
    attempt.save()

    # Sessionni tozalaymiz
    for k in ['exam_question_ids', 'exam_started_at', 'exam_duration']:
        request.session.pop(k, None)

    return redirect('exam:result', attempt_id=attempt.id)


def result_view(request, attempt_id):
    attempt = get_object_or_404(Attempt, pk=attempt_id)
    answers = (attempt.answers
               .select_related('question')
               .all())
    return render(request, 'result.html', {
        'attempt': attempt,
        'answers': answers,
    })
