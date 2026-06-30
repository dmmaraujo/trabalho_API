import uuid
from django.db import models

class Cliente(models.Model):
    STATUS_CHOICES = [
        ('active', 'Ativo'),
        ('inactive', 'Inativo'),
    ]
    SLA_CHOICES = [
        ('basico', 'Básico'),
        ('padrao', 'Padrão'),
        ('premium', 'Premium'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    razao_social = models.CharField(max_length=255, verbose_name="Razão Social", default="")
    nome_fantasia = models.CharField(max_length=255, verbose_name="Nome Fantasia", default="")
    cnpj_cpf = models.CharField(max_length=20, unique=True, verbose_name="CNPJ/CPF", default="")
    inscricao_estadual = models.CharField(max_length=20, blank=True, null=True, verbose_name="Inscrição Estadual")
    segmento = models.CharField(max_length=100, verbose_name="Segmento", default="")
    endereco = models.TextField(verbose_name="Endereço", default="")
    telefone = models.CharField(max_length=20, verbose_name="Telefone", default="")
    email = models.EmailField(verbose_name="E-mail", default="")
    site = models.URLField(blank=True, null=True, verbose_name="Site")
    contato_principal = models.CharField(max_length=100, verbose_name="Contato Principal", default="")
    cargo_contato = models.CharField(max_length=100, verbose_name="Cargo do Contato", default="")
    telefone_contato = models.CharField(max_length=20, verbose_name="Telefone do Contato", default="")
    email_contato = models.EmailField(verbose_name="E-mail do Contato", default="")
    contrato = models.FileField(upload_to='clients/', blank=True, null=True, verbose_name="Contrato")
    sla_nivel = models.CharField(max_length=20, choices=SLA_CHOICES, default='basico', verbose_name="Nível de SLA")
    num_usuarios = models.IntegerField(default=0, verbose_name="Número de Usuários")
    data_inicio = models.DateField(verbose_name="Data de Início", null=True, blank=True)
    data_fim = models.DateField(blank=True, null=True, verbose_name="Data de Fim")
    observacoes = models.TextField(blank=True, null=True, verbose_name="Observações")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active', verbose_name="Status")
    data_cadastro = models.DateTimeField(auto_now_add=True, verbose_name="Data de Cadastro")

    class Meta:
        ordering = ['-data_cadastro']
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"

    def __str__(self):
        return f"{self.nome_fantasia} ({self.cnpj_cpf})"
