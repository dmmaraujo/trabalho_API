# Análise Técnica Consolidada — erp-ufg

Módulo: **clientes**, **itms**, **core**
Doc Level: **essencial**

## 1. Módulo: clientes
Responsável pela gestão de cadastro de clientes.

### Lógica e Fluxo
- **CRUD Padrão**: Utiliza Django Generic Views (`ListView`, `CreateView`, etc.).
- **Busca**: Filtro dinâmico na `ClienteListView` por Nome Fantasia, Razão Social ou CNPJ/CPF usando `Q` objects.
- **Formulários**: Reatividade no front-end via atributos `data-mask` consumidos pelo `IMask.js`.

### Estruturas de Dados (Resumo)
| Tabela | Campos Principais | Relacionamentos |
|--------|-------------------|-----------------|
| `Cliente` | `razao_social`, `cnpj_cpf`, `sla_nivel`, `status` | N/A |

---

## 2. Módulo: itms
Gerenciamento de chamados e mudanças. Implementado com princípios de Arquitetura Limpa.

### Lógica e Fluxo
- **Cálculo de SLA**: Lógica centralizada em `ITMSService._calculate_sla_deadline`. Utiliza uma matriz cruzando `sla_nivel` (Básico, Padrão, Premium) com a `prioridade` (Baixa a Crítica).
- **Geração de Protocolos**: Lógica no método `save` dos modelos para gerar números sequenciais:
  - Tickets: `INC-YYYY-XXXX`
  - Mudanças: `CHG-YYYY-XXXX`
- **Auditoria**: O serviço registra alterações de status na tabela `AuditLogModel`.

### Fluxo de Trabalho (Texto)
1. **Abertura**: Ticket é criado -> SLA é calculado -> Status inicial "Planejamento".
2. **Atendimento**: Técnico é atribuído -> Status muda para "Agendado" ou "Execução".
3. **Encerramento**: Status muda para "Concluído" -> Data de resolução é registrada -> Audit log é gerado.

### Estruturas de Dados (Resumo)
| Tabela | Campos Principais | Relacionamentos |
|--------|-------------------|-----------------|
| `TicketModel` | `ticket_number`, `titulo`, `status`, `prazo` | FK: `Cliente`, FK: `User` |
| `ChangeModel` | `change_number`, `data_planejada`, `status` | FK: `Cliente`, FK: `User`, FK: `TicketModel` |
| `AuditLogModel` | `entity_type`, `action`, `from_state`, `to_state` | FK: `User` |

---

## 3. Módulo: core
Configurações globais.

- **Stack**: Django 5.x, SQLite, Autenticação padrão do Django.
- **I18N**: Configurado para `pt-br` e fuso horário `America/Sao_Paulo`.
- **Static**: Gerencia CSS unificado em `static/css/style.css`.
