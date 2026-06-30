# Domínio e Regras de Negócio — erp-ufg

Este documento descreve o modelo mental e as regras que governam o sistema.

## 1. Glossário de Termos
- **Cliente**: Entidade jurídica ou física que recebe suporte. Possui um **Nível de SLA**.
- **SLA (Service Level Agreement)**: Acordo de nível de serviço que define prazos de resposta baseados na prioridade.
- **Ticket (Chamado)**: Registro de um incidente ou requisição de serviço.
- **Mudança (Change)**: Registro de uma alteração planejada no ambiente ou sistema.
- **Técnico Responsável**: Usuário do sistema encarregado de resolver um Ticket ou executar uma Mudança.

## 2. Regras de Negócio Identificadas

### Clientes e Atendimento
- **Ativação Obrigatória** (🟢 CONFIRMADO): Tickets só podem ser abertos para clientes com status `Ativo`. (Fonte: `ITMSService.open_ticket`)
- **Níveis de SLA** (🟢 CONFIRMADO): Existem três níveis: `Básico`, `Padrão` e `Premium`.

### Prazos e Prioridades
- **Matriz de SLA** (🟢 CONFIRMADO): O prazo de resolução é calculado dinamicamente no momento da abertura:
  - **Premium / Crítica**: 1 hora.
  - **Básico / Baixa**: 48 horas.
  - (Fonte: `ITMSService._calculate_sla_deadline`)

### Identificação e Rastreabilidade
- **Protocolo de Ticket** (🟢 CONFIRMADO): Gerado automaticamente no formato `INC-YYYY-XXXX` (Ex: `INC-2026-0001`).
- **Protocolo de Mudança** (🟢 CONFIRMADO): Gerado automaticamente no formato `CHG-YYYY-XXXX`.
- **Auditoria de Status** (🟢 CONFIRMADO): Toda alteração de status em Tickets é registrada com o estado anterior, novo estado e o usuário executor. (Fonte: `ITMSService.update_ticket_status`)

## 3. Lacunas e Pontos de Atenção (🔴 LACUNA)
- Não há lógica explícita de aprovação de mudanças (CAB - Change Advisory Board) no código, embora o modelo preveja uma lista de aprovadores.
- Não há validação de datas retroativas no cadastro de clientes ou planejamento de mudanças.
