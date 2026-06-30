from django import forms
from .models import TicketModel, ChangeModel

class TicketForm(forms.ModelForm):
    class Meta:
        model = TicketModel
        fields = ['client', 'solicitante', 'tipo', 'categoria', 'titulo', 'descricao', 'prioridade', 'impacto', 'status']
        widgets = {
            'client': forms.Select(attrs={'class': 'form-control'}),
            'solicitante': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nome do solicitante'}),
            'tipo': forms.Select(attrs={'class': 'form-control'}),
            'categoria': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Hardware, Software, Rede'}),
            'titulo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Resumo do problema'}),
            'descricao': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Detalhes técnicos...'}),
            'prioridade': forms.Select(attrs={'class': 'form-control'}),
            'impacto': forms.Select(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }


class ChangeForm(forms.ModelForm):
    class Meta:
        model = ChangeModel
        fields = [
            'client', 'titulo', 'descricao', 'justificativa', 'tipo', 
            'escopo', 'impacto', 'risco', 'status', 'solicitante', 
            'executor', 'data_planejada', 'plano_rollback', 'testes_realizados',
            'ticket_referencia'
        ]
        widgets = {
            'client': forms.Select(attrs={'class': 'form-control'}),
            'titulo': forms.TextInput(attrs={'class': 'form-control'}),
            'descricao': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'justificativa': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'tipo': forms.Select(attrs={'class': 'form-control'}),
            'escopo': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'impacto': forms.Select(attrs={'class': 'form-control'}),
            'risco': forms.Select(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'solicitante': forms.TextInput(attrs={'class': 'form-control'}),
            'executor': forms.Select(attrs={'class': 'form-control'}),
            'data_planejada': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'plano_rollback': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'testes_realizados': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'ticket_referencia': forms.Select(attrs={'class': 'form-control'}),
        }
