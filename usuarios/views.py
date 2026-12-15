from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from .models import Usuario
from .forms import UsuarioForm, UsuarioCreationForm
from .forms import UsuarioUpdateForm

def cadastrar_usuario(request):
    if request.method == "POST":
        form = UsuarioCreationForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Conta criada com sucesso! Faça login.")
            return redirect("usuarios:login")
        else:
            messages.error(request, "Erro ao criar conta. Verifique os dados.")
    else:
        form = UsuarioCreationForm()
    return render(request, "registration/register.html", {"form": form})

def register(request):
    if request.method == "POST":
        form = UsuarioCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Bem Vindo!")
            return redirect("rumix:index")
        else:
            messages.error(request, "Corrija os campos e tente novamente.")
    else:
        form = UsuarioCreationForm()

    return render(request, "registration/register.html", {"form": form})

@login_required(login_url='usuarios:login')
@permission_required("usuarios.view_usuario", raise_exception=True)
def usuarios(request):
    usuarios = Usuario.objects.all().order_by("id")
    return render(request, "usuarios/tabela_usuarios.html", {
        "usuarios": usuarios,
        "nome_pagina": "Usuarios",
    })

@login_required(login_url='usuarios:login')
@permission_required("usuarios.add_usuario", raise_exception=True)
def usuarios_novo(request):
    if request.method == "POST":
        form = UsuarioCreationForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Usuario criado com sucesso.")
            return redirect("usuarios:usuarios")
        messages.error(request, "Erro ao criar usuario.")
    else:
        form = UsuarioCreationForm()
    return render(request, "usuarios/novo_usuario.html", {
        "form": form,
        "titulo_pagina": "Adicionar novo Usuario",
    })

@login_required(login_url='usuarios:login')
@permission_required("usuarios.view_usuario", raise_exception=True)
def usuarios_detalhar(request, id):
    usuario = get_object_or_404(Usuario, id=id)
    return render(request, "usuarios/detalhar.html", {
        "usuario": usuario,
        "titulo_pagina": "Detalhar usuario",
    })

@login_required(login_url='usuarios:login')
@permission_required("usuarios.change_usuario", raise_exception=True)
def usuarios_editar(request, id):
    from .models import TicketSuporte
    usuario = get_object_or_404(Usuario, id=id)
    tem_ticket = TicketSuporte.objects.filter(
        usuario=usuario,
        autoriza_alteracao=True,
        status__in=[TicketSuporte.Status.ABERTO, TicketSuporte.Status.EM_ANDAMENTO]
    ).exists()
    if usuario.id != request.user.id and not tem_ticket:
        messages.error(request, "Alteração bloqueada: este usuário não possui um ticket de suporte ativo autorizando mudanças.")
        return redirect("usuarios:usuarios")
    if request.method == "POST":
        form = UsuarioForm(request.POST, request.FILES, instance=usuario)
        if form.is_valid():
            form.save()
            messages.success(request, "Usuario modificado.")
            return redirect("usuarios:usuarios")
        messages.error(request, "Erro ao mexer em usuario.")
    else:
        form = UsuarioForm(instance=usuario)
    return render(request, "usuarios/editar.html", {
        "form": form,
        "usuario": usuario,
        "titulo_pagina": "Editar usuario",
    })

@login_required(login_url='usuarios:login')
@permission_required("usuarios.delete_usuario", raise_exception=True)
def usuarios_remover(request, id):
    usuario = get_object_or_404(Usuario, id=id)
    if request.method == "POST":
        usuario.delete()
        messages.success(request, "Usuario deletado.")
        return redirect("usuarios:usuarios")
    return render(request, "usuarios/remover.html", {
        "object": usuario,
        "titulo_pagina": "Remover Usuario",
    })

@login_required
def perfil(request):
    return render(request, "usuarios/perfil.html")

@login_required
def editar_perfil(request):
    usuario = request.user
    if request.method == "POST":
        form = UsuarioUpdateForm(request.POST, request.FILES, instance=usuario)
        if form.is_valid():
            form.save()
            return redirect("usuarios:perfil")
    else:
        form = UsuarioUpdateForm(instance=usuario)
    
    return render(request, "usuarios/editar_perfil.html", {
        "titulo": "Editar Perfil",
        "form": form
    })


@login_required(login_url='usuarios:login')
def suporte(request):
    from .models import TicketSuporte, MensagemSuporte
    is_admin = request.user.is_superuser or request.user.is_staff

    if request.method == "POST":
        acao = request.POST.get("acao", "abrir_ticket")

        if acao == "abrir_ticket" and not is_admin:
            assunto = request.POST.get("assunto", "").strip()
            descricao = request.POST.get("descricao", "").strip()
            autoriza = request.POST.get("autoriza_alteracao") == "on"
            if assunto and descricao:
                ticket = TicketSuporte.objects.create(
                    usuario=request.user,
                    assunto=assunto,
                    descricao=descricao,
                    autoriza_alteracao=autoriza,
                )
                MensagemSuporte.objects.create(
                    ticket=ticket,
                    autor=request.user,
                    is_bot=True,
                    texto=f"Ticket #{ticket.id} aberto automaticamente pelo Assistente Rumix. Um administrador responderá por aqui em breve."
                )
                messages.success(request, f"Ticket #{ticket.id} aberto! Acompanhe a resposta do administrador abaixo.")
                return redirect("usuarios:suporte")
            messages.error(request, "Selecione um assunto e descreva sua solicitação.")

        elif acao == "responder_ticket":
            ticket_id = request.POST.get("ticket_id")
            texto = request.POST.get("mensagem", "").strip()
            ticket = get_object_or_404(TicketSuporte, id=ticket_id)
            if is_admin or ticket.usuario_id == request.user.id:
                if texto:
                    MensagemSuporte.objects.create(
                        ticket=ticket,
                        autor=request.user,
                        texto=texto,
                    )
                if is_admin:
                    novo_status = request.POST.get("novo_status")
                    if novo_status in [TicketSuporte.Status.ABERTO, TicketSuporte.Status.EM_ANDAMENTO, TicketSuporte.Status.RESOLVIDO]:
                        ticket.status = novo_status
                    if texto:
                        ticket.resposta_admin = texto
                    ticket.save()
                messages.success(request, "Mensagem enviada no atendimento.")
            return redirect("usuarios:suporte")

    if is_admin:
        tickets = TicketSuporte.objects.select_related("usuario").prefetch_related("mensagens__autor").all()
    else:
        tickets = TicketSuporte.objects.filter(usuario=request.user).prefetch_related("mensagens__autor")

    return render(request, "usuarios/suporte.html", {"tickets": tickets})
