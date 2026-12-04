from django.urls import path
from . import views

urlpatterns = [
    path('', views.listar_prontuarios, name='listar_prontuarios'),
    path('registrar/', views.registrar_atendimento, name='registrar_atendimento_avulso'),
    path('registrar/<int:consulta_id>/', views.registrar_atendimento, name='registrar_atendimento'),
    path('pet/<int:pet_id>/historico/', views.historico_pet, name='historico_pet'),
    path('pet/<int:pet_id>/vacina/nova/', views.registrar_vacina, name='registrar_vacina'),
]