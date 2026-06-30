from django import forms
from .models import Cliente

class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = [
            'razao_social', 'nome_fantasia', 'cnpj_cpf', 'inscricao_estadual',
            'segmento', 'endereco', 'telefone', 'email', 'site',
            'contato_principal', 'cargo_contato', 'telefone_contato', 'email_contato',
            'contrato', 'sla_nivel', 'num_usuarios', 'data_inicio', 'data_fim',
            'observacoes', 'status'
        ]
        widgets = {
            'razao_social': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Razão Social'}),
            'nome_fantasia': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nome Fantasia'}),
            'cnpj_cpf': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '00.000.000/0000-00', 'data-mask': 'document'}),
            'inscricao_estadual': forms.TextInput(attrs={'class': 'form-control'}),
            'segmento': forms.TextInput(attrs={'class': 'form-control'}),
            'endereco': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'telefone': forms.TextInput(attrs={'class': 'form-control', 'data-mask': 'phone'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'site': forms.URLInput(attrs={'class': 'form-control'}),
            'contato_principal': forms.TextInput(attrs={'class': 'form-control'}),
            'cargo_contato': forms.TextInput(attrs={'class': 'form-control'}),
            'telefone_contato': forms.TextInput(attrs={'class': 'form-control', 'data-mask': 'phone'}),
            'email_contato': forms.EmailInput(attrs={'class': 'form-control'}),
            'contrato': forms.FileInput(attrs={'class': 'form-control'}),
            'sla_nivel': forms.Select(attrs={'class': 'form-control'}),
            'num_usuarios': forms.NumberInput(attrs={'class': 'form-control'}),
            'data_inicio': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'data_fim': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'observacoes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }
