# Spec: Unificação de Clientes e Padronização de UI

**Versão:** 1.0
**Status:** Em Revisão
**Autor:** Antigravity
**Data:** 2026-05-13
**Reviewers:** USER

---

## 1. Resumo

Esta spec descreve a unificação das rotas de gerenciamento de clientes, a padronização visual de todas as telas do sistema com base no modelo da tela de cadastro de clientes original, e a implementação de máscaras de entrada em todos os formulários.

---

## 2. Contexto e Motivação

**Problema:**
Atualmente o sistema possui rotas duplicadas para clientes (legado e novo módulo ITMS), interfaces visuais inconsistentes e falta de validações/máscaras nos campos de entrada, o que prejudica a experiência do usuário e a integridade dos dados.

**Evidências:**
- Rotas existentes: `/clientes` e `/itms/clients/`.
- Diferença visual marcante entre as telas do app `clientes` e do app `itms`.
- Usuários inserindo dados sem formatação (CNPJ, telefone, etc).

**Por que agora:**
A inconsistência está gerando confusão operacional e dados sujos no banco de dados, sendo uma correção crítica após a implementação inicial do módulo ITMS.

---

## 3. Goals (Objetivos)

- [ ] G-01: Unificar todas as operações de cliente sob o prefixo `/clientes/`.
- [ ] G-02: Aplicar o padrão visual de `/clientes/novo/` em todas as telas (ITMS e Clientes).
- [ ] G-03: Implementar máscaras para CNPJ, CPF, Telefone, CEP e Datas em todos os formulários.
- [ ] G-04: Remover código duplicado e rotas redundantes.

**Métricas de sucesso:**
| Métrica | Baseline atual | Target | Prazo |
|---------|---------------|--------|-------|
| Rotas duplicadas | 3 | 0 | Imediato |
| Telas padronizadas | 0% | 100% | Imediato |
| Erros de formatação de campo | Médio | Zero | Imediato |

---

## 4. Non-Goals (Fora do Escopo)

- NG-01: Criação de novas entidades de negócio.
- NG-02: Mudança na arquitetura de camadas (Clean Architecture) implementada anteriormente.
- NG-03: Alteração no motor de banco de dados (SQLite).
- NG-04: Implementação de autenticação multi-fator ou mudanças no core de segurança.

---

## 5. Usuários e Personas

**Usuário primário:** Operadores do ERP e técnicos de TI.

**Jornada atual (sem a feature):**
O usuário navega entre menus que levam a telas com visuais diferentes e precisa formatar manualmente dados em campos de texto.

**Jornada futura (com a feature):**
O usuário tem uma experiência fluida, com interface previsível e campos que se auto-formatam ao digitar.

---

## 6. Requisitos Funcionais

### 6.1 Requisitos Principais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | Unificar rotas de cliente | Must | O sistema deve redirecionar `/itms/clients/` para `/clientes/`. |
| RF-02 | Modelo de dados único | Must | O sistema deve utilizar exclusivamente `itms.ClientModel` para todas as operações de cliente. |
| RF-03 | Padronização Visual | Must | O desenvolvedor deve aplicar o CSS e estrutura de `/clientes/novo/` em todas as páginas de formulário. |
| RF-04 | Máscaras de entrada | Must | O sistema deve aplicar máscaras reativas via JavaScript em campos de CPF (000.000.000-00), CNPJ (00.000.000/0000-00) e Telefone. |
| RF-05 | Validação de formulário | Must | O sistema deve validar no front-end se o valor digitado condiz com o tamanho esperado pela máscara antes do envio. |

### 6.2 Fluxo Principal (Happy Path)

1. O usuário acessa o sistema.
2. O menu agora exibe apenas um item "Clientes".
3. Ao clicar, é levado para `/clientes/` com a lista completa.
4. Ao clicar em "Novo", é levado para `/clientes/novo/` com o formulário padronizado e máscaras ativas.

---

## 7. Requisitos Não-Funcionais

| ID | Requisito | Valor alvo | Observação |
|----|-----------|-----------|------------|
| RNF-01 | Usabilidade | Máscaras reativas | As máscaras devem funcionar sem refresh de página. |
| RNF-02 | Consistência | 100% de aderência visual | Nenhuma tela deve manter o estilo antigo do ITMS. |

---

## 8. Design e Interface

**Componentes afetados:**
- `base.html`: Atualização de navegação.
- Todas as pastas `templates/itms/`: Redesenho para seguir o padrão `clientes/cliente_form.html`.
- `static/js/main.js`: (A criar) Inclusão de lógica de máscaras.

**Comportamento esperado:**
- Formulários centralizados com `max-width: 600px` (ou similar conforme referência).
- Uso de links de navegação superior (Breadcrumbs/Voltar).
- Botões seguindo o esquema de cores e tamanhos da referência.

---

## 9. Modelo de Dados

**Entidades modificadas:**
- `itms.ClientModel`: Será o modelo definitivo.
- `clientes.Cliente`: Será descontinuado ou migrado para apontar para a mesma tabela.

---

## 10. Integrações e Dependências

| Dependência | Tipo | Impacto se indisponível |
|-------------|------|------------------------|
| IMask.js (CDN) | Obrigatória | Máscaras deixam de funcionar, mas campos aceitam entrada bruta (fallback). |
| Django Messages | Obrigatória | Usuário não recebe feedback de sucesso/erro. |

---

## 11. Edge Cases e Tratamento de Erros

| Cenário | Trigger | Comportamento esperado |
|---------|---------|----------------------|
| EC-01: CNPJ vs CPF | Mudança de seleção | O sistema deve trocar a máscara dinamicamente se houver toggle, ou aceitar ambos em campo genérico. |
| EC-02: Colar texto formatado | Clipboard | O sistema deve limpar caracteres não-numéricos antes de aplicar a máscara. |
| EC-03: Indisponibilidade CDN | Falha de rede | O script deve falhar silenciosamente permitindo digitação sem máscara. |
| EC-04: Submit com máscara incompleta | Envio | O sistema deve exibir erro de validação de formato. |

---

## 14. Open Questions

| # | Pergunta | Impacto | Dono | Prazo |
|---|---------|---------|------|-------|
| OQ-01 | Devemos unificar as tabelas no banco ou apenas as telas? | Alto | Antigravity | Imediato |

---

## 15. Decisões Tomadas

| Decisão | Racional |
|---------|---------|
| Usar `IMask` ou `VanillaMasker` | Bibliotecas leves que não dependem de jQuery para facilitar manutenção futura. |
| Manter modelo `ClientModel` do ITMS | É mais completo e possui os campos necessários para o sistema atual. |
