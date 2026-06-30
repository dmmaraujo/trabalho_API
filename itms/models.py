import uuid
from django.db import models
from django.contrib.auth.models import User
from clientes.models import Cliente


class TicketModel(models.Model):
    TYPE_CHOICES = [
        ('incident', 'Incidente'),
        ('request', 'Requisição de Serviço'),
    ]
    PRIORITY_CHOICES = [
        ('low', 'Baixa'),
        ('medium', 'Média'),
        ('high', 'Alta'),
        ('critical', 'Crítica'),
    ]
    IMPACT_CHOICES = [
        ('low', 'Baixo'),
        ('medium', 'Médio'),
        ('high', 'Alto'),
    ]
    STATUS_CHOICES = [
        ('planejamento', 'Planejamento'),
        ('agendado', 'Agendado'),
        ('execucao', 'Execução'),
        ('concluido', 'Concluído'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    ticket_number = models.CharField(max_length=20, unique=True, editable=False)
    client = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='tickets', verbose_name="Cliente")
    solicitante = models.CharField(max_length=100, verbose_name="Solicitante")
    tipo = models.CharField(max_length=20, choices=TYPE_CHOICES, verbose_name="Tipo")
    categoria = models.CharField(max_length=100, verbose_name="Categoria")
    titulo = models.CharField(max_length=255, verbose_name="Título")
    descricao = models.TextField(verbose_name="Descrição")
    prioridade = models.CharField(max_length=10, choices=PRIORITY_CHOICES, verbose_name="Prioridade")
    impacto = models.CharField(max_length=10, choices=IMPACT_CHOICES, verbose_name="Impacto")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='planejamento', verbose_name="Status")
    tecnico_responsavel = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_tickets', verbose_name="Técnico Responsável")
    grupo = models.CharField(max_length=100, blank=True, null=True, verbose_name="Grupo")
    data_abertura = models.DateTimeField(auto_now_add=True)
    prazo = models.DateTimeField(blank=True, null=True)
    data_resolucao = models.DateTimeField(blank=True, null=True)
    solucao = models.TextField(blank=True, null=True)
    anexos = models.FileField(upload_to='tickets/', blank=True, null=True)
    feedback_cliente = models.TextField(blank=True, null=True)

    class Meta:
        db_table = 'itms_ticket'
        verbose_name = 'Ticket'
        verbose_name_plural = 'Tickets'

    def save(self, *args, **kwargs):
        if not self.ticket_number:
            from django.utils import timezone
            year = timezone.now().year
            count = TicketModel.objects.filter(data_abertura__year=year).count() + 1
            self.ticket_number = f"INC-{year}-{count:04d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.ticket_number

class ChangeModel(models.Model):
    TYPE_CHOICES = [
        ('normal', 'Normal'),
        ('standard', 'Standard'),
        ('emergency', 'Emergencial'),
    ]
    IMPACT_CHOICES = [
        ('low', 'Baixo'),
        ('medium', 'Médio'),
        ('high', 'Alto'),
    ]
    RISK_CHOICES = [
        ('low', 'Baixo'),
        ('medium', 'Médio'),
        ('high', 'Alto'),
    ]
    STATUS_CHOICES = [
        ('planejamento', 'Planejamento'),
        ('agendado', 'Agendado'),
        ('execucao', 'Execução'),
        ('concluido', 'Concluído'),
    ]
    RESULT_CHOICES = [
        ('success', 'Sucesso'),
        ('failure', 'Falha'),
        ('partial', 'Parcial'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    change_number = models.CharField(max_length=20, unique=True, editable=False)
    client = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='changes')
    titulo = models.CharField(max_length=255)
    descricao = models.TextField()
    justificativa = models.TextField()
    tipo = models.CharField(max_length=20, choices=TYPE_CHOICES)
    escopo = models.TextField()
    impacto = models.CharField(max_length=10, choices=IMPACT_CHOICES)
    risco = models.CharField(max_length=10, choices=RISK_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='planejamento')
    solicitante = models.CharField(max_length=100)
    executor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='executed_changes')
    aprovadores = models.ManyToManyField(User, related_name='approved_changes')
    data_planejada = models.DateTimeField()
    data_implementacao = models.DateTimeField(blank=True, null=True)
    plano_rollback = models.TextField()
    testes_realizados = models.TextField()
    resultado = models.CharField(max_length=20, choices=RESULT_CHOICES, blank=True, null=True)
    anexos = models.FileField(upload_to='changes/', blank=True, null=True)
    ticket_referencia = models.ForeignKey(TicketModel, on_delete=models.SET_NULL, null=True, blank=True, related_name='linked_changes')

    class Meta:
        db_table = 'itms_change'
        verbose_name = 'Mudança'
        verbose_name_plural = 'Mudanças'

    def save(self, *args, **kwargs):
        if not self.change_number:
            from django.utils import timezone
            year = timezone.now().year
            count = ChangeModel.objects.filter(data_planejada__year=year).count() + 1
            self.change_number = f"CHG-{year}-{count:04d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.change_number

class AuditLogModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    entity_type = models.CharField(max_length=50) # Client, Ticket, Change
    entity_id = models.UUIDField()
    action = models.CharField(max_length=100) # Created, Status Changed, Updated
    from_state = models.CharField(max_length=100, blank=True, null=True)
    to_state = models.CharField(max_length=100, blank=True, null=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    details = models.TextField(blank=True, null=True)

    class Meta:
        db_table = 'itms_audit_log'
        ordering = ['-timestamp']
