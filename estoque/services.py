from django.db import transaction
from django.core.exceptions import ValidationError
from .models import Produto, MovimentacaoEstoque


class EstoqueService:
    @staticmethod
    @transaction.atomic
    def registrar_entrada(produto_id, quantidade, motivo="Reposição de estoque"):
        if quantidade <= 0:
            raise ValidationError("A quantidade de entrada deve ser maior que zero.")
        produto = Produto.objects.select_for_update().get(id=produto_id)
        produto.quantidade_atual += quantidade
        produto.save()

        MovimentacaoEstoque.objects.create(
            produto=produto,
            tipo='ENTRADA',
            quantidade=quantidade,
            motivo=motivo
        )
        return produto

    @staticmethod
    @transaction.atomic
    def baixar_estoque(produto_id, quantidade, motivo="Dispensação em atendimento clínico"):
        if quantidade <= 0:
            raise ValidationError("A quantidade de saída deve ser maior que zero.")
        produto = Produto.objects.select_for_update().get(id=produto_id)

        if produto.quantidade_atual < quantidade:
            raise ValidationError(
                f"Estoque insuficiente para '{produto.nome}'. Disponível: {produto.quantidade_atual} {produto.unidade}."
            )

        produto.quantidade_atual -= quantidade
        produto.save()

        MovimentacaoEstoque.objects.create(
            produto=produto,
            tipo='SAIDA',
            quantidade=quantidade,
            motivo=motivo
        )
        return produto