from django.urls import path
from . import views

urlpatterns = [
    path('', views.listar_faturas, name='listar_faturas'),
    path('nova/', views.nova_fatura, name='nova_fatura'),
    path('<int:fatura_id>/pagar/', views.registrar_pagamento, name='registrar_pagamento'),
    path('<int:fatura_id>/cancelar/', views.cancelar_fatura, name='cancelar_fatura'),
]