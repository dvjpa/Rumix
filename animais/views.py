from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from fazendas.models import Fazenda
from .models import Animal
from .forms import AnimalForm

@login_required(login_url='usuarios:login')
def lista(request):
    animais = Animal.objects.filter(fazenda__dono_fazenda=request.user).order_by('id')
    paginator = Paginator(animais, 10)
    page = request.GET.get('p')
    animais_paginados = paginator.get_page(page)
    return render(request, 'animais/animais_lista.html', {
        'titulo': 'Animais',
        'object_list': animais_paginados,
    })

@login_required(login_url='usuarios:login')
def detalhe(request, id):
    animal = get_object_or_404(Animal, id=id, fazenda__dono_fazenda=request.user)
    return render(request, 'animais/animal_detalhe.html', {
        'titulo': animal.nome_animal,
        'animal': animal,
    })

@login_required(login_url='usuarios:login')
def cadastrar(request):
    fazendas_usuario = Fazenda.objects.filter(dono_fazenda=request.user)
    if not fazendas_usuario.exists():
        messages.warning(request, "Você precisa cadastrar uma fazenda antes de registrar um animal.")
        return redirect('fazendas:criar')

    if request.method == 'POST':
        form = AnimalForm(request.POST, request.FILES)
        form.fields['fazenda'].queryset = fazendas_usuario
        if form.is_valid():
            form.save()
            messages.success(request, "Animal cadastrado com sucesso!")
            return redirect('animais:lista')
        messages.error(request, "Verifique os dados e tente novamente.")
    else:
        form = AnimalForm()
        form.fields['fazenda'].queryset = fazendas_usuario
    return render(request, 'animais/animal_form.html', {'form': form, 'titulo': 'Novo Animal'})

@login_required(login_url='usuarios:login')
def editar(request, id):
    animal = get_object_or_404(Animal, id=id, fazenda__dono_fazenda=request.user)
    fazendas_usuario = Fazenda.objects.filter(dono_fazenda=request.user)
    if request.method == 'POST':
        form = AnimalForm(request.POST, request.FILES, instance=animal)
        form.fields['fazenda'].queryset = fazendas_usuario
        if form.is_valid():
            form.save()
            messages.success(request, "Animal atualizado com sucesso!")
            return redirect('animais:detalhe', id=id)
        messages.error(request, "Verifique os dados e tente novamente.")
    else:
        form = AnimalForm(instance=animal)
        form.fields['fazenda'].queryset = fazendas_usuario
    return render(request, 'animais/animal_form.html', {'form': form, 'titulo': 'Editar Animal'})

@login_required(login_url='usuarios:login')
def excluir(request, id):
    animal = get_object_or_404(Animal, id=id, fazenda__dono_fazenda=request.user)
    if request.method == 'POST':
        animal.delete()
        messages.success(request, "Animal excluído com sucesso!")
        return redirect('animais:lista')
    return render(request, 'animais/animal_detalhe.html', {
        'titulo': f'Excluir {animal.nome_animal}',
        'animal': animal,
        'confirm_delete': True,
    })
