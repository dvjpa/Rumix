from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    path('', views.index, name='index'),
    path('<int:conversa_id>/', views.index, name='detalhe'),
    path('iniciar/<int:user_id>/', views.iniciar_conversa, name='iniciar'),
    path('api/<int:conversa_id>/mensagens/', views.api_mensagens, name='api_mensagens'),
    path('api/nao-lidas/', views.api_nao_lidas, name='api_nao_lidas'),
]
