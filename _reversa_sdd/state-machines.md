# Máquinas de Estado — erp-ufg

As entidades **Ticket** e **Mudança** seguem um fluxo de estados simplificado para o gerenciamento do ciclo de vida.

## 1. Ciclo de Vida do Ticket / Mudança
Ambas as entidades compartilham a mesma estrutura de estados (unificada recentemente).

```mermaid
stateDiagram-v2
    [*] --> planejamento: Abertura / Cadastro
    planejamento --> agendado: Agendamento de técnico/data
    agendado --> execucao: Início do trabalho
    execucao --> concluido: Finalização / Entrega
    concluido --> [*]
```

### Estados e Transições (🟡 INFERIDO)
*Nota: O código atual permite a transição direta entre quaisquer estados, mas o fluxo lógico esperado é o sequencial acima.*

| Estado | Descrição | Gatilho Esperado |
|--------|-----------|------------------|
| **Planejamento** | Estado inicial onde os detalhes estão sendo definidos. | Criação do registro. |
| **Agendado** | Quando há um responsável e/ou data definida para ação. | Atribuição de técnico. |
| **Execução** | O trabalho está sendo realizado ativamente. | Início da atividade. |
| **Concluído** | O problema foi resolvido ou a mudança foi implementada. | Registro da solução. |

### Regras de Transição (🟢 CONFIRMADO)
- Ao transitar para **Concluído**, o sistema registra automaticamente a `data_resolucao` e exige (via serviço) a descrição da solução.
