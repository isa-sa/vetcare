from django.db import models
from django.contrib.auth.models import User
from clientes.models import Pet
from agendamentos.models import Consulta
from estoque.models import Produto


class Prontuario(models.Model):
    consulta = models.OneToOneField(
        Consulta, on_delete=models.PROTECT, null=True, blank=True, related_name='prontuario'
    )
    pet = models.ForeignKey(Pet, on_delete=models.PROTECT, related_name='prontuarios')
    veterinario = models.ForeignKey(User, on_delete=models.PROTECT, related_name='atendimentos_realizados')
    data_atendimento = models.DateTimeField(auto_now_add=True)
    anamnese = models.TextField(verbose_name="Anamnese e Exame Físico")
    diagnostico = models.TextField(verbose_name="Diagnóstico Clínico")
    observacoes = models.TextField(blank=True, verbose_name="Observações Gerais")

    class Meta:
        ordering = ['-data_atendimento']

    def __str__(self):
        return f"Prontuário #{self.id} - {self.pet.nome} ({self.data_atendimento.strftime('%d/%m/%Y')})"


class ItemPrescricao(models.Model):
    prontuario = models.ForeignKey(Prontuario, on_delete=models.CASCADE, related_name='prescricoes')
    produto = models.ForeignKey(
        Produto, on_delete=models.PROTECT, null=True, blank=True,
        help_text="Selecione um item do estoque para baixa automática (opcional)"
    )
    medicamento_nome = models.CharField(max_length=150, verbose_name="Medicamento Prescrito")
    quantidade_dispensada = models.PositiveIntegerField(default=1)
    dosagem = models.CharField(max_length=100)
    posologia = models.CharField(max_length=150)

    def __str__(self):
        return f"{self.medicamento_nome} - {self.dosagem} ({self.posologia})"


class Vacina(models.Model):
    pet = models.ForeignKey(Pet, on_delete=models.PROTECT, related_name='vacinas')
    nome_vacina = models.CharField(max_length=120, verbose_name="Vacina / Vermífugo")
    lote = models.CharField(max_length=50, blank=True)
    data_aplicacao = models.DateField()
    data_proxima_dose = models.DateField(null=True, blank=True, verbose_name="Data Prevista de Reforço")
    veterinario = models.ForeignKey(User, on_delete=models.PROTECT)

    class Meta:
        ordering = ['-data_aplicacao']

    def __str__(self):
        return f"{self.nome_vacina} - {self.pet.nome}"