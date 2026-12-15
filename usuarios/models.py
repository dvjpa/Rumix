from django.db import models
from django.contrib.auth.models import AbstractUser

class Usuario(AbstractUser):
    foto_perfil = models.ImageField(upload_to="usuarios/perfil/", blank=True)
    data_nascimento = models.DateField(blank=True, null=True)

class TicketSuporte(models.Model):
    class Status(models.TextChoices):
        ABERTO = 'ABERTO', 'Aberto (Aguardando Suporte)'
        EM_ANDAMENTO = 'EM_ANDAMENTO', 'Em Andamento'
        RESOLVIDO = 'RESOLVIDO', 'Resolvido / Fechado'

    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='tickets_suporte')
    assunto = models.CharField('Assunto', max_length=150)
    descricao = models.TextField('Descrição da Solicitação')
    autoriza_alteracao = models.BooleanField('Autorizo o administrador a realizar alterações na minha conta/dados', default=True)
    status = models.CharField('Status', max_length=20, choices=Status.choices, default=Status.ABERTO)
    resposta_admin = models.TextField('Resposta / Registro do Suporte', blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-criado_em']
        verbose_name = 'Ticket de Suporte'
        verbose_name_plural = 'Tickets de Suporte'

    def __str__(self):
        return f"#{self.id} - {self.usuario.username}: {self.assunto} ({self.get_status_display()})"


class MensagemSuporte(models.Model):
    ticket = models.ForeignKey(TicketSuporte, on_delete=models.CASCADE, related_name='mensagens')
    autor = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    texto = models.TextField('Mensagem')
    is_bot = models.BooleanField(default=False)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['criado_em']

    def __str__(self):
        return f"Ticket #{self.ticket.id} - {self.autor.username}: {self.texto[:30]}"
