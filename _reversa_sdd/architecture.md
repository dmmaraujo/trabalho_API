# Arquitetura do Sistema — erp-ufg

Este documento apresenta a visão técnica estrutural do sistema legado.

## 1. Visão Geral
O sistema é um Monolito Modular construído com Django, focado em operações de ERP básico (Gestão de Clientes) e suporte técnico (ITMS).

## 2. Diagrama C4 — Contexto (Nível 1)

```mermaid
C4Context
    title Diagrama de Contexto do ERP UFG
    
    Person(admin, "Administrador / Técnico", "Usuário interno que gerencia clientes e atende tickets.")
    System(erp, "ERP UFG", "Sistema central de gestão e ITMS.")
    
    Rel(admin, erp, "Gerencia clientes, abre tickets e planeja mudanças", "HTTPS/Browser")
```

## 3. Modelo de Dados (ERD)
Como o sistema possui menos de 5 entidades centrais, o diagrama de relacionamento está detalhado abaixo:

```mermaid
erDiagram
    Cliente ||--o{ TicketModel : "possui"
    Cliente ||--o{ ChangeModel : "possui"
    TicketModel ||--o{ ChangeModel : "vinculado_a"
    User ||--o{ TicketModel : "atribui"
    User ||--o{ ChangeModel : "executa"
    User ||--o{ AuditLogModel : "gera"

    Cliente {
        uuid id PK
        string nome_fantasia
        string cnpj_cpf
        string status
        string sla_nivel
    }

    TicketModel {
        uuid id PK
        string ticket_number UK
        uuid client_id FK
        string status
        datetime prazo
    }

    ChangeModel {
        uuid id PK
        string change_number UK
        uuid client_id FK
        uuid ticket_referencia_id FK
        string status
        datetime data_planejada
    }

    AuditLogModel {
        uuid id PK
        string entity_type
        uuid entity_id
        string action
        uuid user_id FK
    }
```

## 4. Dívidas Técnicas Identificadas (🟡 INFERIDO)
- **Acoplamento**: A lógica de negócio está dividida entre `models.py` (save hooks) e `services.py`, gerando inconsistência na responsabilidade de criação de registros.
- **Testes**: Ausência total de suíte de testes automatizados identificada no Scout.
- **Duplicação**: Lógica de geração de identificadores (`INC-`, `CHG-`) repetida nos métodos `save` dos modelos.
- **Front-end**: Dependência de CDN externa para o `IMask.js`, o que pode causar falhas em ambientes offline ou com instabilidade de rede.
