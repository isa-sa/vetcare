from decimal import Decimal
from django.db import transaction
from django.core.exceptions import ValidationError
from .models import Prontuario, ItemPrescricao
from estoque.services import EstoqueService
from financeiro.services import FinanceiroService


class ProntuarioService:
    @staticmethod
    @transaction.atomic
    def registrar_atendimento(
        pet,
        veterinario,
        anamnese,
        diagnostico,
        observacoes="",
        consulta=None,
        valor_consulta=Decimal('120.00'),
        produto_estoque=None,
        medicamento_nome="",
        quantidade_dispensada=1,
        dosagem="",
        posologia=""
    ):
        if consulta and hasattr(consulta, 'prontuario'):
            raise ValidationError("Esta consulta já possui um prontuário registrado.")

        prontuario = Prontuario.objects.create(
            consulta=consulta,
            pet=pet,
            veterinario=veterinario,
            anamnese=anamnese,
            diagnostico=diagnostico,
            observacoes=observacoes
        )

        valor_total_fatura = Decimal(valor_consulta)
        descricao_fatura = f"Atendimento Clínico - {pet.nome}"

        # Se houve prescrição médica, registra e realiza baixa integrada no estoque
        nome_final_med = produto_estoque.nome if produto_estoque else medicamento_nome.strip()
        if nome_final_med:
            ItemPrescricao.objects.create(
                prontuario=prontuario,
                produto=produto_estoque,
                medicamento_nome=nome_final_med,
                quantidade_dispensada=quantidade_dispensada,
                dosagem=dosagem or "Conforme orientação",
                posologia=posologia or "Uso contínuo / conforme receita"
            )

            if produto_estoque:
                EstoqueService.baixar_estoque(
                    produto_id=produto_estoque.id,
                    quantidade=quantidade_dispensada,
                    motivo=f"Prescrição Prontuário #{prontuario.id} ({pet.nome})"
                )
                custo_insumo = produto_estoque.preco_unitario * quantidade_dispensada
                valor_total_fatura += custo_insumo
                descricao_fatura += f" + {quantidade_dispensada}x {produto_estoque.nome}"

        # Conclui a consulta vinculada, se houver
        if consulta:
            consulta.status = 'CONCLUIDA'
            consulta.save()

        # Gera automaticamente a cobrança no módulo financeiro
        if valor_total_fatura > 0:
            FinanceiroService.gerar_fatura(
                tutor=pet.tutor,
                descricao=descricao_fatura,
                valor_total=valor_total_fatura,
                consulta=consulta
            )

        return prontuario