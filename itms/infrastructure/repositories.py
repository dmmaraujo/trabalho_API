from typing import List, Optional
import uuid
from django.utils import timezone
from ..domain.entities import ClientEntity, TicketEntity, ChangeEntity
from ..domain.repositories import ClientRepository, TicketRepository, ChangeRepository
from ..models import TicketModel, ChangeModel, AuditLogModel
from clientes.models import Cliente

class DjangoClientRepository(ClientRepository):
    def _to_entity(self, model: Cliente) -> ClientEntity:
        return ClientEntity(
            id=model.id,
            razao_social=model.razao_social,
            nome_fantasia=model.nome_fantasia,
            cnpj_cpf=model.cnpj_cpf,
            inscricao_estadual=model.inscricao_estadual,
            segmento=model.segmento,
            endereco=model.endereco,
            telefone=model.telefone,
            email=model.email,
            site=model.site,
            contato_principal=model.contato_principal,
            cargo_contato=model.cargo_contato,
            telefone_contato=model.telefone_contato,
            email_contato=model.email_contato,
            contrato_path=model.contrato.name if model.contrato else None,
            sla_nivel=model.sla_nivel,
            num_usuarios=model.num_usuarios,
            data_inicio=model.data_inicio,
            data_fim=model.data_fim,
            observacoes=model.observacoes,
            status=model.status,
            data_cadastro=model.data_cadastro
        )

    def save(self, client: ClientEntity) -> ClientEntity:
        model, created = Cliente.objects.update_or_create(
            id=client.id,
            defaults={
                'razao_social': client.razao_social,
                'nome_fantasia': client.nome_fantasia,
                'cnpj_cpf': client.cnpj_cpf,
                'inscricao_estadual': client.inscricao_estadual,
                'segmento': client.segmento,
                'endereco': client.endereco,
                'telefone': client.telefone,
                'email': client.email,
                'site': client.site,
                'contato_principal': client.contato_principal,
                'cargo_contato': client.cargo_contato,
                'telefone_contato': client.telefone_contato,
                'email_contato': client.email_contato,
                'sla_nivel': client.sla_nivel,
                'num_usuarios': client.num_usuarios,
                'data_inicio': client.data_inicio,
                'data_fim': client.data_fim,
                'observacoes': client.observacoes,
                'status': client.status,
            }
        )
        return self._to_entity(model)

    def get_by_id(self, client_id: uuid.UUID) -> Optional[ClientEntity]:
        try:
            model = Cliente.objects.get(id=client_id)
            return self._to_entity(model)
        except Cliente.DoesNotExist:
            return None

    def list_all(self) -> List[ClientEntity]:
        return [self._to_entity(m) for m in Cliente.objects.all()]

class DjangoTicketRepository(TicketRepository):
    def _to_entity(self, model: TicketModel) -> TicketEntity:
        return TicketEntity(
            id=model.id,
            ticket_number=model.ticket_number,
            client_id=model.client.id,
            solicitante=model.solicitante,
            tipo=model.tipo,
            categoria=model.categoria,
            titulo=model.titulo,
            descricao=model.descricao,
            prioridade=model.prioridade,
            impacto=model.impacto,
            status=model.status,
            tecnico_responsavel_id=model.tecnico_responsavel.id if model.tecnico_responsavel else None,
            grupo=model.grupo,
            data_abertura=model.data_abertura,
            prazo=model.prazo,
            data_resolucao=model.data_resolucao,
            solucao=model.solucao,
            anexos_path=model.anexos.name if model.anexos else None,
            feedback_cliente=model.feedback_cliente
        )

    def save(self, ticket: TicketEntity) -> TicketEntity:
        model, created = TicketModel.objects.update_or_create(
            id=ticket.id,
            defaults={
                'ticket_number': ticket.ticket_number,
                'client_id': ticket.client_id,
                'solicitante': ticket.solicitante,
                'tipo': ticket.tipo,
                'categoria': ticket.categoria,
                'titulo': ticket.titulo,
                'descricao': ticket.descricao,
                'prioridade': ticket.prioridade,
                'impacto': ticket.impacto,
                'status': ticket.status,
                'tecnico_responsavel_id': ticket.tecnico_responsavel_id,
                'grupo': ticket.grupo,
                'prazo': ticket.prazo,
                'data_resolucao': ticket.data_resolucao,
                'solucao': ticket.solucao,
                'feedback_cliente': ticket.feedback_cliente,
            }
        )
        return self._to_entity(model)

    def get_by_id(self, ticket_id: uuid.UUID) -> Optional[TicketEntity]:
        try:
            model = TicketModel.objects.get(id=ticket_id)
            return self._to_entity(model)
        except TicketModel.DoesNotExist:
            return None

    def get_next_ticket_number(self, year: int) -> str:
        count = TicketModel.objects.filter(data_abertura__year=year).count() + 1
        return f"INC-{year}-{count:04d}"

class DjangoChangeRepository(ChangeRepository):
    def _to_entity(self, model: ChangeModel) -> ChangeEntity:
        return ChangeEntity(
            id=model.id,
            change_number=model.change_number,
            client_id=model.client.id,
            titulo=model.titulo,
            descricao=model.descricao,
            justificativa=model.justificativa,
            tipo=model.tipo,
            escopo=model.escopo,
            impacto=model.impacto,
            risco=model.risco,
            status=model.status,
            solicitante=model.solicitante,
            executor_id=model.executor.id if model.executor else None,
            aprovadores_ids=[u.id for u in model.aprovadores.all()],
            data_planejada=model.data_planejada,
            data_implementacao=model.data_implementacao,
            plano_rollback=model.plano_rollback,
            testes_realizados=model.testes_realizados,
            resultado=model.resultado,
            anexos_path=model.anexos.name if model.anexos else None,
            ticket_referencia_id=model.ticket_referencia.id if model.ticket_referencia else None
        )

    def save(self, change: ChangeEntity) -> ChangeEntity:
        model, created = ChangeModel.objects.update_or_create(
            id=change.id,
            defaults={
                'change_number': change.change_number,
                'client_id': change.client_id,
                'titulo': change.titulo,
                'descricao': change.descricao,
                'justificativa': change.justificativa,
                'tipo': change.tipo,
                'escopo': change.escopo,
                'impacto': change.impacto,
                'risco': change.risco,
                'status': change.status,
                'solicitante': change.solicitante,
                'executor_id': change.executor_id,
                'data_planejada': change.data_planejada,
                'data_implementacao': change.data_implementacao,
                'plano_rollback': change.plano_rollback,
                'testes_realizados': change.testes_realizados,
                'resultado': change.resultado,
                'ticket_referencia_id': change.ticket_referencia_id,
            }
        )
        if change.aprovadores_ids:
            model.aprovadores.set(change.aprovadores_ids)
        return self._to_entity(model)

    def get_by_id(self, change_id: uuid.UUID) -> Optional[ChangeEntity]:
        try:
            model = ChangeModel.objects.get(id=change_id)
            return self._to_entity(model)
        except ChangeModel.DoesNotExist:
            return None
