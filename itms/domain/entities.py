from dataclasses import dataclass, field
from datetime import datetime, date
from typing import List, Optional
import uuid

@dataclass
class ClientEntity:
    razao_social: str
    nome_fantasia: str
    cnpj_cpf: str
    segmento: str
    endereco: str
    telefone: str
    email: str
    contato_principal: str
    cargo_contato: str
    telefone_contato: str
    email_contato: str
    data_inicio: date
    id: uuid.UUID = field(default_factory=uuid.uuid4)
    inscricao_estadual: Optional[str] = None
    site: Optional[str] = None
    contrato_path: Optional[str] = None
    sla_nivel: str = 'basico'
    num_usuarios: int = 0
    data_fim: Optional[date] = None
    observacoes: Optional[str] = None
    status: str = 'active'
    data_cadastro: datetime = field(default_factory=datetime.now)

@dataclass
class TicketEntity:
    client_id: uuid.UUID
    solicitante: str
    tipo: str
    categoria: str
    titulo: str
    descricao: str
    prioridade: str
    impacto: str
    id: uuid.UUID = field(default_factory=uuid.uuid4)
    ticket_number: str = ""
    status: str = 'open'
    tecnico_responsavel_id: Optional[int] = None
    grupo: Optional[str] = None
    data_abertura: datetime = field(default_factory=datetime.now)
    prazo: Optional[datetime] = None
    data_resolucao: Optional[datetime] = None
    solucao: Optional[str] = None
    anexos_path: Optional[str] = None
    feedback_cliente: Optional[str] = None

@dataclass
class ChangeEntity:
    client_id: uuid.UUID
    titulo: str
    descricao: str
    justificativa: str
    tipo: str
    escopo: str
    impacto: str
    risco: str
    solicitante: str
    data_planejada: datetime
    plano_rollback: str
    testes_realizados: str
    id: uuid.UUID = field(default_factory=uuid.uuid4)
    change_number: str = ""
    status: str = 'requested'
    executor_id: Optional[int] = None
    aprovadores_ids: List[int] = field(default_factory=list)
    data_implementacao: Optional[datetime] = None
    resultado: Optional[str] = None
    anexos_path: Optional[str] = None
    ticket_referencia_id: Optional[uuid.UUID] = None
