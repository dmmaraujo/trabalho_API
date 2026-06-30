from abc import ABC, abstractmethod
from typing import List, Optional
import uuid
from .entities import ClientEntity, TicketEntity, ChangeEntity

class ClientRepository(ABC):
    @abstractmethod
    def save(self, client: ClientEntity) -> ClientEntity:
        pass

    @abstractmethod
    def get_by_id(self, client_id: uuid.UUID) -> Optional[ClientEntity]:
        pass

    @abstractmethod
    def list_all(self) -> List[ClientEntity]:
        pass

class TicketRepository(ABC):
    @abstractmethod
    def save(self, ticket: TicketEntity) -> TicketEntity:
        pass

    @abstractmethod
    def get_by_id(self, ticket_id: uuid.UUID) -> Optional[TicketEntity]:
        pass

    @abstractmethod
    def get_next_ticket_number(self, year: int) -> str:
        pass

class ChangeRepository(ABC):
    @abstractmethod
    def save(self, change: ChangeEntity) -> ChangeEntity:
        pass

    @abstractmethod
    def get_by_id(self, change_id: uuid.UUID) -> Optional[ChangeEntity]:
        pass
