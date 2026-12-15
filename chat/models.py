from django.db import models
from django.conf import settings

class Conversa(models.Model):
    participantes = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='conversas')
    atualizada_em = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-atualizada_em']

    def __str__(self):
        nomes = ", ".join([u.username for u in self.participantes.all()])
        return f"Conversa ({nomes})"

    def outro_participante(self, usuario):
        return self.participantes.exclude(id=usuario.id).first()


class Mensagem(models.Model):
    conversa = models.ForeignKey(Conversa, on_delete=models.CASCADE, related_name='mensagens')
    remetente = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='mensagens_enviadas')
    texto = models.TextField(max_length=2000)
    enviada_em = models.DateTimeField(auto_now_add=True)
    lida = models.BooleanField(default=False)

    class Meta:
        ordering = ['enviada_em']

    def __str__(self):
        return f"{self.remetente.username}: {self.texto[:30]}"
