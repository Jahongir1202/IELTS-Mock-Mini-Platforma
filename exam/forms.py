from django import forms
from .models import Question

class SubmitForm(forms.Form):
    # Dinamik ravishda viewda fieldlar qo'shiladi
    pass

def build_submit_form(questions):
    """ Har bir savol uchun radio field yaratadi """
    class _F(forms.Form):
        pass

    for q in questions:
        _F.base_fields[f'q_{q.id}'] = forms.ChoiceField(
            label=q.text,
            choices=[('A', q.option_a), ('B', q.option_b), ('C', q.option_c), ('D', q.option_d)],
            widget=forms.RadioSelect,
            required=False  # bo'sh qoldirsa ham bo'ladi
        )
    return _F
