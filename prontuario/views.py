from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.core.exceptions import ValidationError
from clientes.models import Pet
from agendamentos.models import Consulta
from .models import Prontuario
from .forms import AtendimentoForm, VacinaForm
from .services import ProntuarioService


@login_required
@permission_required('prontuario.view_prontuario', login_url='painel')
def listar_prontuarios(request):
    prontuarios = Prontuario.objects.select_related('pet', 'pet__tutor', 'veterinario').prefetch_related('prescricoes').all()
    return render(request, 'prontuario/lista.html', {'prontuarios': prontuarios})


@login_required
@permission_required('prontuario.add_prontuario', login_url='painel')
def registrar_atendimento(request, consulta_id=None):
    consulta = get_object_or_404(Consulta, id=consulta_id) if consulta_id else None

    if request.method == 'POST':
        form = AtendimentoForm(request.POST)
        if form.is_valid():
            try:
                pet = consulta.pet if consulta else form.cleaned_data['pet']
                ProntuarioService.registrar_atendimento(
                    pet=pet,
                    veterinario=request.user,
                    anamnese=form.cleaned_data['anamnese'],
                    diagnostico=form.cleaned_data['diagnostico'],
                    observacoes=form.cleaned_data['observacoes'],
                    consulta=consulta,
                    valor_consulta=form.cleaned_data['valor_consulta'],
                    produto_estoque=form.cleaned_data['produto_estoque'],
                    medicamento_nome=form.cleaned_data['medicamento_nome'],
                    quantidade_dispensada=form.cleaned_data['quantidade_dispensada'],
                    dosagem=form.cleaned_data['dosagem'],
                    posologia=form.cleaned_data['posologia'],
                )
                messages.success(request, 'Atendimento clínico registrado, estoque atualizado e fatura gerada!')
                return redirect('historico_pet', pet_id=pet.id)
            except ValidationError as e:
                form.add_error(None, e.message)
    else:
        initial = {'pet': consulta.pet} if consulta else {}
        form = AtendimentoForm(initial=initial)
        if consulta:
            form.fields['pet'].disabled = True

    return render(request, 'prontuario/form_atendimento.html', {
        'form': form,
        'consulta': consulta,
    })


@login_required
@permission_required('prontuario.view_prontuario', login_url='painel')
def historico_pet(request, pet_id):
    pet = get_object_or_404(Pet.objects.select_related('tutor'), id=pet_id)
    prontuarios = pet.prontuarios.select_related('veterinario').prefetch_related('prescricoes').all()
    vacinas = pet.vacinas.select_related('veterinario').all()
    return render(request, 'prontuario/historico_pet.html', {
        'pet': pet,
        'prontuarios': prontuarios,
        'vacinas': vacinas,
    })


@login_required
@permission_required('prontuario.add_vacina', login_url='painel')
def registrar_vacina(request, pet_id):
    pet = get_object_or_404(Pet, id=pet_id)
    if request.method == 'POST':
        form = VacinaForm(request.POST)
        if form.is_valid():
            vacina = form.save(commit=False)
            vacina.pet = pet
            vacina.veterinario = request.user
            vacina.save()
            messages.success(request, f'Vacina "{vacina.nome_vacina}" registrada para {pet.nome}!')
            return redirect('historico_pet', pet_id=pet.id)
    else:
        form = VacinaForm()
    return render(request, 'prontuario/form_vacina.html', {'form': form, 'pet': pet})