from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, permission_required
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.db.models import Sum
from django.core.exceptions import ValidationError
from .models import Fatura
from .forms import FaturaForm
from .services import FinanceiroService


@login_required
@permission_required('financeiro.view_fatura', login_url='painel')
def listar_faturas(request):
    faturas = Fatura.objects.select_related('tutor', 'consulta').all()
    total_recebido = faturas.filter(status='PAGA').aggregate(Sum('valor_total'))['valor_total__sum'] or 0
    total_pendente = faturas.filter(status='PENDENTE').aggregate(Sum('valor_total'))['valor_total__sum'] or 0
    return render(request, 'financeiro/lista.html', {
        'faturas': faturas,
        'total_recebido': total_recebido,
        'total_pendente': total_pendente,
    })


@login_required
@permission_required('financeiro.add_fatura', login_url='painel')
def nova_fatura(request):
    if request.method == 'POST':
        form = FaturaForm(request.POST)
        if form.is_valid():
            try:
                FinanceiroService.gerar_fatura(
                    tutor=form.cleaned_data['tutor'],
                    descricao=form.cleaned_data['descricao'],
                    valor_total=form.cleaned_data['valor_total']
                )
                messages.success(request, 'Fatura gerada com sucesso!')
                return redirect('listar_faturas')
            except ValidationError as e:
                form.add_error(None, e.message)
    else:
        form = FaturaForm()
    return render(request, 'financeiro/form.html', {'form': form})


@login_required
@permission_required('financeiro.change_fatura', login_url='painel')
@require_POST
def registrar_pagamento(request, fatura_id):
    forma = request.POST.get('forma_pagamento', 'PIX')
    try:
        FinanceiroService.registrar_pagamento(fatura_id, forma)
        messages.success(request, f'Pagamento registrado via {forma}!')
    except ValidationError as e:
        messages.error(request, e.message)
    return redirect('listar_faturas')


@login_required
@permission_required('financeiro.change_fatura', login_url='painel')
@require_POST
def cancelar_fatura(request, fatura_id):
    try:
        FinanceiroService.cancelar_fatura(fatura_id)
        messages.success(request, 'Fatura cancelada.')
    except ValidationError as e:
        messages.error(request, e.message)
    return redirect('listar_faturas')