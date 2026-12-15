from django.contrib import admin
from .models import Animal
from usuarios.admin import usuario_tem_ticket_ativo

@admin.register(Animal)
class AnimalAdmin(admin.ModelAdmin):
    list_display = ('id', 'nome_animal', 'classificacao_animal', 'porte_animal', 'fazenda', 'criado_em')
    list_filter = ('classificacao_animal', 'porte_animal', 'genero_animal')
    search_fields = ('nome_animal', 'identificacao_animal', 'fazenda__nome_fazenda')

    def has_change_permission(self, request, obj=None):
        if obj is None:
            return True
        if not obj.fazenda:
            return True
        if obj.fazenda.dono_fazenda_id == request.user.id:
            return True
        return usuario_tem_ticket_ativo(obj.fazenda.dono_fazenda)
