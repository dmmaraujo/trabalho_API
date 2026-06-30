# Spec: Correção de Fluxo de Tickets e Implementação de Mudanças (ITMS)

**Versão:** 1.1
**Status:** Em Revisão
**Autor:** Antigravity
**Data:** 2026-05-13
**Reviewers:** USER

---

## 1. Resumo

Esta spec detalha a correção de bugs críticos no fluxo de tickets (inconsistência na listagem) e a implementação completa da funcionalidade de Gerenciamento de Mudanças (Changes) no módulo ITMS, seguindo o padrão visual premium e arquitetura limpa do sistema.

---

## 2. Contexto e Motivação

**Problema:**
1. **Tickets:** Usuários criam tickets que aparecem no contador do Dashboard, mas são invisíveis na tela de listagem, impedindo a gestão básica (visualização, edição, exclusão).
2. **Mudanças:** Funcionalidade de "Mudanças" é inexistente na UI, apesar de haver suporte no modelo de dados, impedindo o registro de alterações planejadas na infraestrutura/serviços.

**Evidências:**
- Erro técnico identificado em `TicketListView.get_queryset` (ausência de retorno).
- Ausência de rotas, views e templates para a entidade `ChangeModel`.

**Por que agora:**
A falta de visibilidade dos tickets torna o sistema inutilizável para suporte, e a ausência de mudanças impede o compliance básico de processos de TI.

---

## 3. Goals (Objetivos)

- [ ] G-01: Corrigir a listagem de tickets para garantir 100% de visibilidade dos registros criados.
- [ ] G-02: Implementar CRUD completo para Mudanças (Listar, Criar, Editar, Excluir).
- [ ] G-03: Garantir consistência de dados entre Dashboard e Listagens.
- [ ] G-04: Aplicar o padrão visual premium (CSS unificado, IMask.js) em todas as novas telas.

**Métricas de sucesso:**
| Métrica | Baseline atual | Target | Prazo |
|---------|---------------|--------|-------|
| Tickets visíveis na lista | 0% (Bug) | 100% | Imediato |
| Telas de Mudança funcionais | 0 | 4 | Imediato |
| Erros de JS no console | Desconhecido | 0 | Imediato |

---

## 4. Non-Goals (Fora do Escopo)

- NG-01: Implementação de workflow complexo de aprovação de mudanças (apenas CRUD básico).
- NG-02: Automação de envio de e-mails/notificações.
- NG-03: Mudanças na estrutura de tabelas do banco de dados (usar o que já existe).

---

## 5. Usuários e Personas

**Usuário primário:** Analistas de TI e Gestores de Mudança.

**Jornada atual (sem a feature):**
- Ticket: Cria -> Recebe confirmação -> Não encontra o ticket para trabalhar.
- Mudança: Não consegue registrar nada no sistema.

**Jornada futura (com a feature):**
- Ticket: Cria -> Redirecionado para lista -> Ticket aparece no topo -> Consegue gerenciar.
- Mudança: Acessa menu -> Registra mudança -> Vincula ao cliente/ticket -> Visualiza no Dashboard.

---

## 6. Requisitos Funcionais

### 6.1 Requisitos Principais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | Correção de `get_queryset` em Tickets | Must | O método deve retornar o queryset filtrado. |
| RF-02 | Listagem de Mudanças | Must | Tela acessível em `/itms/mudancas/` com tabela padronizada. |
| RF-03 | Cadastro de Mudanças | Must | Formulário com todos os campos do `ChangeModel` e máscaras de data. |
| RF-04 | Edição de Mudanças | Must | Possibilidade de alterar status e detalhes da mudança. |
| RF-05 | Exclusão de Mudanças | Must | Botão de exclusão com confirmação. |
| RF-06 | Integração no Menu | Must | Link "Mudanças" visível na barra lateral/superior. |

### 6.2 Fluxo Principal (Mudanças)

1. O usuário clica em "Mudanças" no menu.
2. O sistema exibe a lista de mudanças cadastradas.
3. O usuário clica em "Nova Mudança".
4. O usuário preenche os campos (Título, Cliente, Tipo, Data Planejada, etc).
5. O sistema valida, salva e redireciona para a lista com mensagem de sucesso.

---

## 7. Requisitos Não-Funcionais

| ID | Requisito | Valor alvo | Observação |
|----|-----------|-----------|------------|
| RNF-01 | Reatividade | Máscaras IMask.js | Campos de data e telefone devem ser validados no front. |
| RNF-02 | UX | Redirecionamento correto | Após criar/editar, sempre voltar para a listagem correspondente. |
| RNF-03 | UI | Design Premium | Seguir o CSS padrão `erp-ufg`. |

---

## 8. Design e Interface

**Componentes afetados:**
- `itms/urls.py`: Novas rotas para Mudanças.
- `itms/views.py`: Novas views baseadas em `ListView`, `CreateView`, etc.
- `templates/itms/change_list.html`: Nova tela de listagem.
- `templates/itms/change_form.html`: Nova tela de formulário.
- `templates/itms/ticket_list.html`: Correção de possíveis erros de template.
- `templates/base.html`: Inclusão do link no menu.

---

## 9. Modelo de Dados

**Entidades utilizadas:**
- `itms.TicketModel`
- `itms.ChangeModel`
- `clientes.Cliente`

*Nota: Nenhuma alteração de esquema necessária.*

---

## 10. Integrações e Dependências

| Dependência | Tipo | Impacto se indisponível |
|-------------|------|------------------------|
| IMask.js (CDN) | Opcional | Campos funcionam sem máscara (entrada bruta). |
| Django Admin | Obrigatória | Usado para gestão de usuários (técnicos/aprovadores). |
| SQLite | Obrigatória | Sistema indisponível para gravação/leitura. |

---

## 11. Edge Cases e Tratamento de Erros

| Cenário | Trigger | Comportamento esperado |
|---------|---------|----------------------|
| EC-01: Busca vazia | Filtro sem resultados | Exibir mensagem "Nenhum registro encontrado". |
| EC-02: Data planejada no passado | Cadastro | Permitir, mas destacar visualmente na lista (cor amarela/alerta). |
| EC-03: Ticket referenciado deletado | Cascading | `SET_NULL` no `ChangeModel` (vínculo removido, mudança mantida). |
| EC-04: Timeout no carregamento CDN | Rede lenta | O formulário deve ser renderizado normalmente mesmo sem o JS da máscara. |
| EC-05: Tentativa de edição por não-dono | Permissão | (MVP: Permitir qualquer logado, Futuro: Bloquear). |

---

## 14. Open Questions

| # | Pergunta | Impacto | Dono | Prazo |
|---|---------|---------|------|-------|
| OQ-01 | O contador do Dashboard para Mudanças deve filtrar apenas "Solicitadas"? | Baixo | Antigravity | Imediato |

---

## 15. Decisões Tomadas

| Decisão | Racional |
|---------|---------|
| Usar Views Baseadas em Classe (CBVs) | Consistência com o restante do app `itms`. |
| Reutilizar `ITMSService` | Manter a lógica de negócio centralizada na camada de aplicação. |
