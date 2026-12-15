from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.http import JsonResponse
from django.db.models import Count
from .models import Conversa, Mensagem

User = get_user_model()

def _obter_ou_criar_conversa(user1, user2):
    conversas = (
        Conversa.objects.filter(participantes=user1)
        .filter(participantes=user2)
        .annotate(num_p=Count('participantes'))
        .filter(num_p=2)
    )
    if conversas.exists():
        return conversas.first()
    conversa = Conversa.objects.create()
    conversa.participantes.add(user1, user2)
    return conversa


@login_required(login_url='usuarios:login')
def index(request, conversa_id=None):
    if request.user.is_superuser or request.user.is_staff:
        return redirect('usuarios:suporte')
    conversas_qs = request.user.conversas.all().order_by('-atualizada_em')
    lista_conversas = []
    for c in conversas_qs:
        outro = c.outro_participante(request.user)
        if outro:
            nao_lidas = c.mensagens.filter(lida=False).exclude(remetente=request.user).count()
            ultima = c.mensagens.last()
            lista_conversas.append({
                'obj': c,
                'outro': outro,
                'nao_lidas': nao_lidas,
                'ultima': ultima,
            })

    conversa_ativa = None
    outro_usuario = None
    if conversa_id:
        conversa_ativa = get_object_or_404(Conversa, id=conversa_id, participantes=request.user)
        outro_usuario = conversa_ativa.outro_participante(request.user)
        conversa_ativa.mensagens.filter(lida=False).exclude(remetente=request.user).update(lida=True)

    usuarios_disponiveis = User.objects.exclude(id=request.user.id).order_by('username')

    return render(request, 'chat/index.html', {
        'titulo': 'Chat',
        'lista_conversas': lista_conversas,
        'conversa_ativa': conversa_ativa,
        'outro_usuario': outro_usuario,
        'usuarios_disponiveis': usuarios_disponiveis,
    })


@login_required(login_url='usuarios:login')
def iniciar_conversa(request, user_id):
    if user_id == request.user.id:
        return redirect('chat:index')
    destinatario = get_object_or_404(User, id=user_id)
    conversa = _obter_ou_criar_conversa(request.user, destinatario)
    return redirect('chat:detalhe', conversa_id=conversa.id)


@login_required(login_url='usuarios:login')
def api_mensagens(request, conversa_id):
    conversa = get_object_or_404(Conversa, id=conversa_id, participantes=request.user)

    if request.method == 'POST':
        texto = request.POST.get('texto', '').strip()
        if texto:
            Mensagem.objects.create(
                conversa=conversa,
                remetente=request.user,
                texto=texto
            )
            conversa.save()

    conversa.mensagens.filter(lida=False).exclude(remetente=request.user).update(lida=True)

    after_id = request.GET.get('after_id')
    qs = conversa.mensagens.select_related('remetente').all()
    if after_id and after_id.isdigit():
        qs = qs.filter(id__gt=int(after_id))

    dados = [
        {
            'id': m.id,
            'remetente': m.remetente.get_full_name() or m.remetente.username,
            'minha': m.remetente_id == request.user.id,
            'texto': m.texto,
            'hora': m.enviada_em.strftime('%d/%m %H:%M'),
        }
        for m in qs
    ]
    return JsonResponse({'mensagens': dados})


@login_required(login_url='usuarios:login')
def api_nao_lidas(request):
    nao_lidas_qs = (
        Mensagem.objects.filter(
            conversa__participantes=request.user,
            lida=False
        )
        .exclude(remetente=request.user)
        .select_related('remetente', 'conversa')
        .order_by('-id')
    )
    total = nao_lidas_qs.count()
    ultima = nao_lidas_qs.first()

    dados_ultima = None
    if ultima:
        dados_ultima = {
            'id': ultima.id,
            'conversa_id': ultima.conversa_id,
            'remetente': ultima.remetente.get_full_name() or ultima.remetente.username,
            'texto': ultima.texto[:80],
        }

    return JsonResponse({
        'total': total,
        'ultima': dados_ultima,
    })


@login_required(login_url='usuarios:login')
def api_nao_lidas(request):
    nao_lidas_qs = (
        Mensagem.objects.filter(
            conversa__participantes=request.user,
            lida=False
        )
        .exclude(remetente=request.user)
        .select_related('remetente', 'conversa')
        .order_by('-id')
    )
    total = nao_lidas_qs.count()
    ultima = nao_lidas_qs.first()

    dados_ultima = None
    if ultima:
        dados_ultima = {
            'id': ultima.id,
            'conversa_id': ultima.conversa_id,
            'remetente': ultima.remetente.get_full_name() or ultima.remetente.username,
            'texto': ultima.texto[:80],
        }

    return JsonResponse({
        'total': total,
        'ultima': dados_ultima,
    })
