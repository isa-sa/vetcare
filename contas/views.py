from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import never_cache
from django.contrib import messages
from django.db.models import Sum, F
from .forms import CadastroForm
from clientes.models import Tutor, Pet
from agendamentos.models import Consulta
from estoque.models import Produto
from financeiro.models import Fatura


def signup(request):
    if request.user.is_authenticated:
        return redirect('painel')

    if request.method == 'POST':
        form = CadastroForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cadastro realizado com sucesso! Faça login para acessar o sistema.')
            return redirect('login')
    else:
        form = CadastroForm()

    return render(request, 'registration/signup.html', {'form': form})


@never_cache
@login_required
def painel(request):
    contexto = {
        'total_tutores': Tutor.objects.count(),
        'total_pets': Pet.objects.count(),
        'consultas_ativas': Consulta.objects.filter(status__in=['AGENDADA', 'EM_ATENDIMENTO']).count(),
        'estoque_critico': Produto.objects.filter(quantidade_atual__lte=F('estoque_minimo')).count(),
        'faturamento_recebido': Fatura.objects.filter(status='PAGA').aggregate(Sum('valor_total'))['valor_total__sum'] or 0,
        'faturamento_pendente': Fatura.objects.filter(status='PENDENTE').aggregate(Sum('valor_total'))['valor_total__sum'] or 0,
    }
    return render(request, 'painel.html', contexto)