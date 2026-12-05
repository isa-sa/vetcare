from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.core.exceptions import ValidationError
from .models import Produto, MovimentacaoEstoque
from .forms import ProdutoForm
from .services import EstoqueService


@login_required
@permission_required('estoque.view_produto', login_url='painel')
def listar_estoque(request):
    produtos = Produto.objects.all()
    movimentacoes = MovimentacaoEstoque.objects.select_related('produto')[:10]
    total_criticos = sum(1 for p in produtos if p.em_nivel_critico)
    return render(request, 'estoque/lista.html', {
        'produtos': produtos,
        'movimentacoes': movimentacoes,
        'total_criticos': total_criticos,
    })


@login_required
@permission_required('estoque.add_produto', login_url='painel')
def cadastrar_produto(request):
    if request.method == 'POST':
        form = ProdutoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Produto cadastrado no estoque com sucesso!')
            return redirect('listar_estoque')
    else:
        form = ProdutoForm()
    return render(request, 'estoque/form.html', {'form': form, 'titulo': 'Cadastrar Insumo / Medicamento'})


@login_required
@permission_required('estoque.change_produto', login_url='painel')
def editar_produto(request, produto_id):
    produto = get_object_or_404(Produto, id=produto_id)
    if request.method == 'POST':
        form = ProdutoForm(request.POST, instance=produto)
        if form.is_valid():
            form.save()
            messages.success(request, f'Produto "{produto.nome}" atualizado!')
            return redirect('listar_estoque')
    else:
        form = ProdutoForm(instance=produto)
    return render(request, 'estoque/form.html', {'form': form, 'titulo': f'Editar: {produto.nome}'})


@login_required
@permission_required('estoque.change_produto', login_url='painel')
@require_POST
def registrar_entrada_estoque(request, produto_id):
    try:
        qtd = int(request.POST.get('quantidade', 0))
        EstoqueService.registrar_entrada(produto_id, qtd, motivo="Reposição manual via painel")
        messages.success(request, f'Entrada de {qtd} unidade(s) registrada!')
    except (ValueError, ValidationError) as e:
        msg = e.message if hasattr(e, 'message') else 'Quantidade inválida.'
        messages.error(request, msg)
    return redirect('listar_estoque')