# Functional Specification & Implementation Plan

## 1. Overview

The system is a lightweight IT Service Management (ITSM) application intended to manage **Clients**, **Incidents / Service Requests**, and **Technological Changes**. It will be built with the same technology stack as the existing ERP project (Python, Django, sqlite, HTML/CSS/JS, possibly React front‑end). The implementation will be modular, following a **Clean Architecture** style with separate layers for **Domain**, **Application**, **Infrastructure**, and **Presentation**.

---

## 2. Functional Specification (SDD)

### 2.1. Modules & Data Models

| Module | Entity | Fields (type) | Description |
|-------|--------|---------------|-------------|
| **Client Management** | `Client` | `id` (UUID PK), `razao_social` (str), `nome_fantasia` (str), `cnpj_cpf` (str), `inscricao_estadual` (str, optional), `segmento` (str), `endereco` (Text), `telefone` (str), `email` (EmailField), `site` (URLField), `contato_principal` (str), `cargo_contato` (str), `telefone_contato` (str), `email_contato` (EmailField), `contrato` (FileField), `sla_nivel` (Choice), `num_usuarios` (int), `data_inicio` (date), `data_fim` (date), `observacoes` (Text), `status` (Choice), `data_cadastro` (auto now) |
| **Incident / Service Request** | `Ticket` | `id` (UUID PK), `cliente` (FK → Client), `solicitante` (str), `tipo` (Choice: Incident / Request), `categoria` (Choice), `titulo` (str), `descricao` (Text), `prioridade` (Choice), `impacto` (Choice), `status` (Workflow Choice), `tecnico_responsavel` (FK → User), `grupo` (Choice), `data_abertura` (auto now), `prazo` (datetime, calculated), `data_resolucao` (datetime), `solucao` (Text), `anexos` (FileField), `feedback_cliente` (Text/Rating) |
| **Change Management** | `Change` | `id` (UUID PK), `cliente` (FK → Client), `titulo` (str), `descricao` (Text), `justificativa` (Text), `tipo` (Choice: Normal / Standard / Emergency), `escopo` (Text), `impacto` (Choice), `risco` (Choice), `status` (Workflow Choice), `solicitante` (str), `executor` (FK → User), `aprovadores` (ManyToMany → User), `data_planejada` (datetime), `data_implementacao` (datetime), `plano_rollback` (Text), `testes_realizados` (Text), `resultado` (Choice), `anexos` (FileField) |

### 2.2. Use Cases

1. **Create / Edit / Inactivate Client** – CRUD UI, searchable list, attachment upload.
2. **Open Ticket** – Portal (optional) or admin UI, selects client, fills fields, auto‑generates ticket number.
3. **Update Ticket Status** – Technician changes status, adds solution, uploads evidence.
4. **Create Change** – Planner fills change form, goes through approval workflow.
5. **Link Ticket → Change** – When a ticket requires a planned change, a reference is created.
6. **Dashboard** – Summaries of open tickets, SLA compliance, change status.
7. **Notifications** – Email sent on ticket assignment, status change, SLA breach, contract expiry.
8. **Audit Log** – Every state transition recorded with user and timestamp.

### 2.3. Business Rules

- Ticket number format: `INC-YYYY-####` (auto‑increment per year).
- Change number format: `CHG-YYYY-####`.
- SLA deadline is computed from client’s SLA level + ticket priority.
- Only users with role **Manager** can approve changes.
- Inactive clients cannot have new tickets.
- Attachments are stored under `media/clients/`, `media/tickets/`, `media/changes/`.

---

## 3. Architecture (Software‑Architecture Skill Output)

```mermaid
flowchart TB
    subgraph Presentation
        UI[Web UI (Django Templates / optional React)] -->|REST/HTML| API[API Layer]
    end
    subgraph Application
        Service[Service / Use‑case layer]
    end
    subgraph Domain
        Entities[Domain Entities: Client, Ticket, Change]
        Repos[Repository Interfaces]
    end
    subgraph Infrastructure
        ORM[ Django ORM / sqlite ]
        Email[SMTP / Async Mailer]
        Storage[File Storage (local or S3)]
    end
    UI --> Service
    Service --> Entities
    Service --> Repos
    Repos --> ORM
    Service --> Email
    Service --> Storage
```

- **Layered (Clean) Architecture** ensures business rules are independent of Django specifics.
- **Dependency Inversion**: Domain layer depends only on abstract repositories; concrete implementations live in infrastructure.
- **Testing**: Unit tests target domain and service layers; integration tests hit the API.
- **Deployment**: Docker compose with services `web`, `db`, `mailhog`.

---

## 4. Implementation Plan (Phased)

| Phase | Tasks | Owner | Duration |
|-------|-------|-------|----------|
| **0. Setup** | Create `spec` folder, add this document, initialise Git branch `feature/itms-modules` | Dev Lead | 0.5 day |
| **1. Data Model** | Add Django models for `Client`, `Ticket`, `Change`; migrations; admin registration | Backend | 2 days |
| **2. Repository Layer** | Define abstract repository interfaces in `core/repositories.py`; implement with Django ORM | Backend | 1 day |
| **3. Service Layer** | Implement use‑case services: `client_service`, `ticket_service`, `change_service` (create, update, list, status transitions) | Backend | 2 days |
| **4. API / Views** | REST endpoints (DRF) or class‑based views for CRUD; permission classes per role | Backend | 2 days |
| **5. UI** | Build Django templates (or React components) for client list, ticket board, change form; integrate with Bootstrap 5 + custom CSS for premium look; add client‑side validation | Front‑end | 3 days |
| **6. Notifications** | Configure Celery beat tasks to send SLA warnings, contract expiry alerts, assignment emails | Backend | 1 day |
| **7. Dashboard** | Charts with Chart.js; KPI cards (open tickets, SLA breached, changes pending) | Front‑end | 1 day |
| **8. Tests** | Write unit tests for services, integration tests for API, and **E2E Cypress** scenarios (see Section 5) | QA | 3 days |
| **9. Documentation** | Update README, API docs (Swagger), user guide, deployment guide | Docs | 1 day |
| **10. Release** | Merge to `main`, tag v1.0‑itms, deploy to staging, run smoke tests | DevOps | 0.5 day |

### Risk Mitigation
- **Data Migration**: Existing ERP tables are isolated; new tables added, no breaking changes.
- **Performance**: Index `client_id` on tickets & changes; paginate list views.
- **Security**: Use Django’s built‑in CSRF, restrict file types for uploads.

---

## 5. End‑to‑End Test Scenarios (Cypress)

| Test ID | Description | Steps | Expected Result |
|---------|-------------|-------|-----------------|
| **E2E-01** | Create a new client | 1. Login as admin. 2. Navigate to *Clients > New*. 3. Fill all required fields, upload a contract PDF. 4. Submit. | Client appears in list with status *Ativo* and contract link works. |
| **E2E-02** | Open a ticket for a client | 1. From client detail page click *Open Ticket*. 2. Fill title, description, select *Incident*, priority *High*. 3. Submit. | Ticket created with number `INC-2026-0001`, status *Aberto*, SLA deadline shown. |
| **E2E-03** | Technician updates ticket status | 1. Login as tech user. 2. Open the ticket. 3. Change status to *Em Atendimento*, add solution notes, upload screenshot. 4. Click *Resolve*. | Status moves to *Resolvido*, solution visible, attachment downloadable. |
| **E2E-04** | Change request workflow | 1. Login as manager. 2. Create a change (type *Normal*). 3. Assign approvers, set planned window. 4. Approver logs in, approves. 5. Executor executes, marks *Implementada*. | Change status progresses through *Solicitada → Aprovada → Em Execução → Implementada* with timestamps recorded. |
| **E2E-05** | SLA breach notification | 1. Create ticket with priority *Critical* for a client with SLA *Básico* (2h). 2. Fast‑forward time (Cypress `cy.clock`). 3. Verify email sent to manager after 2 h. | Email arrives with subject *SLA breach – Ticket INC‑…*. |
| **E2E-06** | Dashboard aggregates | 1. Populate several tickets/changes via API. 2. Visit dashboard page. 3. Verify KPI cards show correct counts (open tickets, overdue SLA, pending changes). | Numbers match backend data, charts render correctly. |

### Running the E2E Suite
```bash
# install Cypress (if not already)
npm install cypress --save-dev
# open test runner
npx cypress open
# or headless execution
npx cypress run
```

---

## 6. Acceptance Criteria

- All CRUD operations functional with proper validation.
- Ticket and Change numbers autogenerated.
- SLA calculations correct and displayed.
- Email notifications sent as per rules.
- Dashboard reflects real‑time data.
- 80 %+ unit test coverage; all Cypress tests pass on CI.
- UI follows premium design guidelines (Google Fonts *Inter*, dark‑mode support, subtle hover animations).

---

*Prepared using the **sdd-spec** and **software-architecture** skills.*
