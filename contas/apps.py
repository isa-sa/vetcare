from django.apps import AppConfig
from django.db.models.signals import post_migrate


def configurar_grupos_padrao(sender, **kwargs):
    from django.contrib.auth.models import Group, Permission

    vet_group, _ = Group.objects.get_or_create(name='Veterinario')
    perms_vet = Permission.objects.filter(
        content_type__app_label__in=['prontuario', 'estoque'],
        codename__in=[
            'view_prontuario', 'add_prontuario', 'add_vacina',
            'view_produto', 'add_produto', 'change_produto',
        ]
    )
    vet_group.permissions.set(perms_vet)

    rec_group, _ = Group.objects.get_or_create(name='Recepcao')
    perms_rec = Permission.objects.filter(
        content_type__app_label='financeiro',
        codename__in=['view_fatura', 'add_fatura', 'change_fatura']
    )
    rec_group.permissions.set(perms_rec)


class ContasConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'contas'

    def ready(self):
        post_migrate.connect(configurar_grupos_padrao)