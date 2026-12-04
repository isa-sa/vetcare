from django.db import models


class Produto(models.Model):
    CATEGORIAS = [
        ('MEDICAMENTO', 'Medicamento'),
        ('VACINA', 'Vacina'),
        ('INSUMO', 'Insumo Hospitalar'),
        ('OUTRO', 'Outro'),
    ]

    nome = models.CharField(max_length=150)
    categoria = models.CharField(max_length=20, choices=CATEGORIAS, default='MEDICAMENTO')
    unidade = models.CharField(max_length=20, default='UN', help_text="Ex: UN, ML, CX, FR")
    quantidade_atual = models.PositiveIntegerField(default=0)
    estoque_minimo = models.PositiveIntegerField(default=5)
    preco_unitario = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        ordering = ['nome']

    @property
    def em_nivel_critico(self):
        return self.quantidade_atual <= self.estoque_minimo

    def __str__(self):
        return f"{self.nome} (Saldo: {self.quantidade_atual} {self.unidade} - R$ {self.preco_unitario})"


class MovimentacaoEstoque(models.Model):
    TIPOS = [
        ('ENTRADA', 'Entrada / Reposição'),
        ('SAIDA', 'Saída / Dispensação'),
    ]

    produto = models.ForeignKey(Produto, on_delete=models.PROTECT, related_name='movimentacoes')
    tipo = models.CharField(max_length=10, choices=TIPOS)
    quantidade = models.PositiveIntegerField()
    motivo = models.CharField(max_length=255)
    data_movimentacao = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-data_movimentacao']