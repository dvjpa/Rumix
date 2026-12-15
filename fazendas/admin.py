from django.contrib import admin
from .models import Fazenda
from usuarios.admin import usuario_tem_ticket_ativo

@admin.register(Fazenda)
class FazendaAdmin(admin.ModelAdmin):
    list_display = ('id', 'nome_fazenda', 'dono_fazenda', 'criado_em')
    search_fields = ('nome_fazenda', 'dono_fazenda__username')

    def has_change_permission(self, request, obj=None):
        if obj is None:
            return True
        if obj.dono_fazenda_id == request.user.id:
            return True
        return usuario_tem_ticket_ativo(obj.dono_fazenda)
