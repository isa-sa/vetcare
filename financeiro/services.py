from decimal import Decimal
from django.db import transaction
from django.utils import timezone
from django.core.exceptions import ValidationError
from .models import Fatura


class FinanceiroService:
    @staticmethod
    @transaction.atomic
    def gerar_fatura(tutor, descricao, valor_total, consulta=None):
        if Decimal(valor_total) <= 0:
            raise ValidationError("O valor da fatura deve ser maior que zero.")
        return Fatura.objects.create(
            tutor=tutor,
            consulta=consulta,
            descricao=descricao,
            valor_total=valor_total,
            status='PENDENTE'
        )

    @staticmethod
    @transaction.atomic
    def registrar_pagamento(fatura_id, forma_pagamento):
        fatura = Fatura.objects.select_for_update().get(id=fatura_id)
        if fatura.status != 'PENDENTE':
            raise ValidationError("Apenas faturas pendentes podem ser quitadas.")
        fatura.status = 'PAGA'
        fatura.forma_pagamento = forma_pagamento
        fatura.paga_em = timezone.now()
        fatura.save()
        return fatura

    @staticmethod
    @transaction.atomic
    def cancelar_fatura(fatura_id):
        fatura = Fatura.objects.select_for_update().get(id=fatura_id)
        if fatura.status == 'PAGA':
            raise ValidationError("Não é possível cancelar uma fatura já paga.")
        fatura.status = 'CANCELADA'
        fatura.save()
        return fatura