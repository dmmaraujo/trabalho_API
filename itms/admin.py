from django.contrib import admin
from .models import TicketModel, ChangeModel, AuditLogModel

@admin.register(TicketModel)
class TicketAdmin(admin.ModelAdmin):
    list_display = ('ticket_number', 'client', 'titulo', 'prioridade', 'status', 'prazo')
    search_fields = ('ticket_number', 'titulo', 'descricao')
    list_filter = ('prioridade', 'status', 'tipo')
    readonly_fields = ('ticket_number',)

@admin.register(ChangeModel)
class ChangeAdmin(admin.ModelAdmin):
    list_display = ('change_number', 'client', 'titulo', 'tipo', 'status')
    search_fields = ('change_number', 'titulo')
    list_filter = ('tipo', 'status', 'impacto', 'risco')
    readonly_fields = ('change_number',)

@admin.register(AuditLogModel)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('timestamp', 'entity_type', 'action', 'user')
    list_filter = ('entity_type', 'action')
    readonly_fields = ('timestamp', 'entity_type', 'entity_id', 'action', 'from_state', 'to_state', 'user', 'details')
