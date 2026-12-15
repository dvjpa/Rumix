from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario, TicketSuporte

def usuario_tem_ticket_ativo(usuario):
    return TicketSuporte.objects.filter(
        usuario=usuario,
        autoriza_alteracao=True,
        status__in=[TicketSuporte.Status.ABERTO, TicketSuporte.Status.EM_ANDAMENTO]
    ).exists()

@admin.register(TicketSuporte)
class TicketSuporteAdmin(admin.ModelAdmin):
    list_display = ('id', 'usuario', 'assunto', 'status', 'autoriza_alteracao', 'criado_em')
    list_filter = ('status', 'autoriza_alteracao')
    search_fields = ('usuario__username', 'usuario__email', 'assunto')
    readonly_fields = ('usuario', 'assunto', 'descricao', 'autoriza_alteracao', 'criado_em', 'atualizado_em')

@admin.register(Usuario)
class CustomUsuarioAdmin(UserAdmin):
    list_display = ('id', 'username', 'email', 'first_name', 'last_name', 'is_active', 'is_staff', 'ticket_ativo')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    # Oculta o campo de senha (hash) e permissões internas sensíveis
    exclude = ('password',)
    readonly_fields = ('last_login', 'date_joined')

    fieldsets = (
        ('Dados Públicos / Cadastrais', {
            'fields': ('username', 'first_name', 'last_name', 'email', 'foto_perfil', 'data_nascimento')
        }),
        ('Status da Conta', {
            'fields': ('is_active', 'is_staff', 'last_login', 'date_joined')
        }),
    )

    @admin.display(boolean=True, description='Ticket Suporte Ativo?')
    def ticket_ativo(self, obj):
        return usuario_tem_ticket_ativo(obj)

    def has_change_permission(self, request, obj=None):
        if obj is None:
            return True
        if obj.id == request.user.id:
            return True
        return usuario_tem_ticket_ativo(obj)

    def has_delete_permission(self, request, obj=None):
        if obj is None:
            return True
        if obj.id == request.user.id:
            return False
        return usuario_tem_ticket_ativo(obj)
