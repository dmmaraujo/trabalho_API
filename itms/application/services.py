import uuid
from datetime import timedelta
from django.utils import timezone
from ..domain.entities import TicketEntity, ClientEntity, ChangeEntity
from ..domain.repositories import ClientRepository, TicketRepository, ChangeRepository

class ITMSService:
    def __init__(self, 
                 client_repo: ClientRepository, 
                 ticket_repo: TicketRepository, 
                 change_repo: ChangeRepository):
        self.client_repo = client_repo
        self.ticket_repo = ticket_repo
        self.change_repo = change_repo

    def create_client(self, data: dict) -> ClientEntity:
        client = ClientEntity(**data)
        return self.client_repo.save(client)

    def open_ticket(self, client_id: uuid.UUID, data: dict) -> TicketEntity:
        client = self.client_repo.get_by_id(client_id)
        if not client or client.status != 'active':
            raise ValueError("Cliente inexistente ou inativo.")

        now = timezone.now()
        ticket_number = self.ticket_repo.get_next_ticket_number(now.year)
        
        # Calculate SLA Deadline
        prazo = self._calculate_sla_deadline(client.sla_nivel, data['prioridade'], now)
        
        ticket = TicketEntity(
            client_id=client_id,
            ticket_number=ticket_number,
            prazo=prazo,
            **data
        )
        return self.ticket_repo.save(ticket)

    def _calculate_sla_deadline(self, sla_nivel: str, prioridade: str, start_time):
        sla_matrix = {
            'basico': {'low': 48, 'medium': 24, 'high': 8, 'critical': 4},
            'padrao': {'low': 24, 'medium': 12, 'high': 4, 'critical': 2},
            'premium': {'low': 12, 'medium': 6, 'high': 2, 'critical': 1},
        }
        hours = sla_matrix.get(sla_nivel, sla_matrix['basico']).get(prioridade, 24)
        return start_time + timedelta(hours=hours)

    def update_ticket_status(self, ticket_id: uuid.UUID, new_status: str, user_id: int, solucao: str = None) -> TicketEntity:
        from ..models import AuditLogModel
        ticket = self.ticket_repo.get_by_id(ticket_id)
        if not ticket:
            raise ValueError("Ticket não encontrado.")
        
        old_status = ticket.status
        ticket.status = new_status
        if new_status == 'concluido':
            ticket.data_resolucao = timezone.now()
            ticket.solucao = solucao
        
        updated_ticket = self.ticket_repo.save(ticket)
        
        # Record Audit Log
        AuditLogModel.objects.create(
            entity_type='Ticket',
            entity_id=ticket.id,
            action='Status Changed',
            from_state=old_status,
            to_state=new_status,
            user_id=user_id,
            details=f"Status alterado de {old_status} para {new_status}"
        )
        
        return updated_ticket

    def create_change(self, client_id: uuid.UUID, data: dict) -> ChangeEntity:
        # Similar logic for Change
        now = timezone.now()
        # In a real app we'd have a change number generator too
        change = ChangeEntity(
            client_id=client_id,
            **data
        )
        # Note: change_number logic is usually in repo or here
        if not change.change_number:
             change.change_number = f"CHG-{now.year}-{uuid.uuid4().hex[:4].upper()}"
        
        return self.change_repo.save(change)
