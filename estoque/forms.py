from django import forms
from .models import Produto


class ProdutoForm(forms.ModelForm):
    class Meta:
        model = Produto
        fields = ['nome', 'categoria', 'unidade', 'quantidade_atual', 'estoque_minimo', 'preco_unitario']
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Amoxicilina 250mg'}),
            'categoria': forms.Select(attrs={'class': 'form-select'}),
            'unidade': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'UN, CX, FR'}),
            'quantidade_atual': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'estoque_minimo': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'preco_unitario': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
        }