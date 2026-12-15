from django import forms
from .models import Animal

class AnimalForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['fazenda'].required = True
        self.fields['fazenda'].empty_label = "Selecione uma fazenda..."

    class Meta:
        model = Animal
        fields = [
            'fazenda',
            'nome_animal',
            'genero_animal',
            'porte_animal',
            'classificacao_animal',
            'identificacao_animal',
            'foto_animal',
            'vacinas_animal',
            'observacao_animal',
        ]
        widgets = {
            "observacao_animal": forms.Textarea(attrs={"rows": 4})
        }
