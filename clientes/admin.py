from django.contrib import admin
from .models import Cliente

@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('nome_fantasia', 'razao_social', 'cnpj_cpf', 'email', 'status', 'data_cadastro')
    search_fields = ('nome_fantasia', 'razao_social', 'cnpj_cpf', 'email')
    list_filter = ('status', 'sla_nivel', 'data_cadastro')
    ordering = ('-data_cadastro',)
