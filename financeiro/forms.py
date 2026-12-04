from django import forms
from .models import Fatura


class FaturaForm(forms.ModelForm):
    class Meta:
        model = Fatura
        fields = ['tutor', 'descricao', 'valor_total']
        widgets = {
            'tutor': forms.Select(attrs={'class': 'form-select'}),
            'descricao': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Consulta clínica + Vacina V10'}),
            'valor_total': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
        }