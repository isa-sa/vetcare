from django.db import models
from clientes.models import Tutor
from agendamentos.models import Consulta


class Fatura(models.Model):
    STATUS_CHOICES = [
        ('PENDENTE', 'Pendente'),
        ('PAGA', 'Paga'),
        ('CANCELADA', 'Cancelada'),
    ]

    FORMAS_PAGAMENTO = [
        ('PIX', 'Pix'),
        ('CREDITO', 'Cartão de Crédito'),
        ('DEBITO', 'Cartão de Débito'),
        ('DINHEIRO', 'Dinheiro'),
    ]

    tutor = models.ForeignKey(Tutor, on_delete=models.PROTECT, related_name='faturas')
    consulta = models.OneToOneField(
        Consulta, on_delete=models.PROTECT, null=True, blank=True, related_name='fatura'
    )
    descricao = models.CharField(max_length=255)
    valor_total = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='PENDENTE')
    forma_pagamento = models.CharField(max_length=15, choices=FORMAS_PAGAMENTO, blank=True)
    criada_em = models.DateTimeField(auto_now_add=True)
    paga_em = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-criada_em']

    def __str__(self):
        return f"Fatura #{self.id} - {self.tutor.nome} (R$ {self.valor_total})"