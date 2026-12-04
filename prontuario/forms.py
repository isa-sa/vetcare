from django import forms
from clientes.models import Pet
from estoque.models import Produto
from .models import Vacina


class AtendimentoForm(forms.Form):
    pet = forms.ModelChoiceField(
        queryset=Pet.objects.select_related('tutor').all(),
        label="Paciente (Pet)",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    anamnese = forms.CharField(
        label="Anamnese e Exame Físico",
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Queixa principal, temperatura, mucosas, comportamento...'})
    )
    diagnostico = forms.CharField(
        label="Diagnóstico Clínico",
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Suspeita ou diagnóstico confirmado'})
    )
    observacoes = forms.CharField(
        required=False,
        label="Observações e Recomendações",
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 2})
    )

    # Prescrição e Integração com Estoque
    produto_estoque = forms.ModelChoiceField(
        queryset=Produto.objects.all(),
        required=False,
        label="Medicamento do Estoque",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    medicamento_nome = forms.CharField(
        required=False,
        label="Ou digite medicamento manipulado/externo",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Preencha caso não use item do estoque'})
    )
    quantidade_dispensada = forms.IntegerField(
        initial=1,
        min_value=1,
        label="Quantidade",
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
    dosagem = forms.CharField(
        required=False,
        label="Dosagem",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 1 comprimido / 2 ml'})
    )
    posologia = forms.CharField(
        required=False,
        label="Posologia / Frequência",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: A cada 12h por 7 dias'})
    )

    # Integração com Faturamento
    valor_consulta = forms.DecimalField(
        initial=120.00,
        min_value=0,
        decimal_places=2,
        label="Valor Base da Consulta (R$)",
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'})
    )


class VacinaForm(forms.ModelForm):
    class Meta:
        model = Vacina
        fields = ['nome_vacina', 'lote', 'data_aplicacao', 'data_proxima_dose']
        widgets = {
            'nome_vacina': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: V10 Polivalente, Antirrábica'}),
            'lote': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Lote do fabricante'}),
            'data_aplicacao': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'data_proxima_dose': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        }