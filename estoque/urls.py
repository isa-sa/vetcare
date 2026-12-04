from django.urls import path
from . import views

urlpatterns = [
    path('', views.listar_estoque, name='listar_estoque'),
    path('novo/', views.cadastrar_produto, name='cadastrar_produto'),
    path('<int:produto_id>/editar/', views.editar_produto, name='editar_produto'),
    path('<int:produto_id>/entrada/', views.registrar_entrada_estoque, name='registrar_entrada_estoque'),
]