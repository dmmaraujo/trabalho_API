# Documentação Técnica do Sistema ERP-UFG (ITMS + IA)

## 1. Visão Geral
O **ERP-UFG** é um sistema de gestão integrada focado no gerenciamento de clientes e serviços de TI (ITMS - IT Management System). Desenvolvido com uma arquitetura robusta e moderna, o sistema permite o controle de cadastros de clientes, abertura de tickets de suporte (incidentes e requisições) com cálculo automático de SLA, gestão de mudanças críticas no ambiente tecnológico e integração direta com serviços de inteligência artificial de ajuda ao diagnóstico.

O ecossistema é composto por duas APIs em paralelo:
- **ERP Principal (Django)**: Roda na porta `8000`.
- **Microsserviço de IA (FastAPI)**: Roda na porta `8001`.

---

## 2. Tecnologias Utilizadas
- **Monólito/Backend Principal:** Django 5.2.13
- **Microsserviço de IA:** FastAPI 0.110.x + Uvicorn
- **Modelos de IA:** Gemini 2.5 Flash (`gemini-2.5-flash`)
- **Banco de Dados:** SQLite (padrão de desenvolvimento)
- **Segurança:** Autenticação HTTP Bearer Token + criptografia JWT no FastAPI. LoginRequiredMixin e proteção contra CSRF no Django.
- **Outras Ferramentas:**
  - Padrões de **Domain-Driven Design (DDD)**: O módulo `itms` utiliza camadas de Domínio, Aplicação, Infraestrutura (Repositórios) e Apresentação, garantindo manutenibilidade e separação de conceitos.
  - Logging estruturado via biblioteca Python `logging` no Django e no FastAPI.

---

## 3. Estrutura do Projeto
O projeto está organizado nos seguintes diretórios principais:
- `core/`: Configurações centrais do Django (`settings.py`, `urls.py`).
- `clientes/`: Módulo de gerenciamento de dados cadastrais de clientes.
- `itms/`: Módulo que lida com tickets e mudanças, implementando lógica de negócios desacoplada via serviços.
- `ai_api/`: Microsserviço independente em FastAPI responsável pelas chamadas de Inteligência Artificial.
  - `main.py`: Código fonte principal com modelos Pydantic, segurança Bearer e rotas de integração do Gemini.
  - `Dockerfile` & `docker-compose.yml`: Suporte a conteinerização para execução isolada.
- `templates/`: Contém os arquivos HTML do sistema, organizados por app.
- `static/`: Armazena arquivos CSS, JS e imagens.

---

## 4. Funcionalidades do Sistema
- **Autenticação de Usuários:** Sistema seguro de acesso com redirecionamento inteligente após o login.
- **Gestão de Clientes (CRUD):** Cadastro detalhado com informações como CNPJ/CPF, Contato Principal, Nível de SLA e Status.
- **Gestão de Tickets (ITMS):**
  - Abertura de Incidentes e Requisições.
  - **Cálculo Automático de Prazo (SLA):** O sistema define o prazo de resolução automaticamente baseando-se no nível do cliente (Básico, Padrão, Premium) e na prioridade do ticket.
  - Controle de Status: Planejamento, Agendado, Execução e Concluído.
- **Serviços de IA Integrados (FastAPI):**
  - **Sugestão de Resolução (Troubleshooting):** Disponível através do botão "Ajuda IA" dentro da edição de um ticket. Analisa as informações do ticket e cria um roteiro detalhado para o técnico de suporte resolver a falha.
  - **Chat Analítico de Tickets:** Disponível na aba "Chat Tickets". Permite conversar diretamente com uma IA que possui contexto completo de todos os tickets abertos no banco de dados.
- **Gestão de Mudanças:** Controle de mudanças de infraestrutura ou software, com vinculação a tickets e fluxo de aprovação.
- **Log de Auditoria:** Registro detalhado de todas as alterações de status em tickets e mudanças, identificando o usuário responsável.

---

## 5. Modelos de Dados (DB)
- **Cliente:** Armazena dados mestres dos clientes. O campo `sla_nivel` é crucial para as integrações com o módulo de serviços.
- **TicketModel:** Registra os chamados de suporte. Possui chave estrangeira para `Cliente` e `User` (técnico). Gera automaticamente números sequenciais como `INC-2026-XXXX`.
- **ChangeModel:** Gerencia as solicitações de mudança. Pode estar vinculado a um `TicketModel` de origem.
- **AuditLogModel:** Tabela técnica para histórico de alterações de estado do sistema.

---

## 6. Rotas e Endpoints

### Rotas do ERP Django (Porta 8000)
| Rota | Descrição |
|------|-----------|
| `/` | Redirecionamento automático para a lista de clientes. |
| `/login/` | Interface de autenticação do sistema. |
| `/clientes/` | Lista, visualização e gestão de clientes. |
| `/itms/dashboard/` | Painel geral com indicadores de tickets abertos e mudanças pendentes. |
| `/itms/tickets/` | Gestão completa de tickets de suporte. |
| `/itms/tickets/chat/` | Interface web do Chat Analítico com a IA. |
| `/itms/mudancas/` | Gestão de solicitações de mudança. |
| `/admin/` | Painel administrativo do Django para gestão técnica. |

### Endpoints da API de IA FastAPI (Porta 8001)
| Endpoint | Método | Descrição | Segurança |
|----------|--------|-----------|-----------|
| `/v1/ticket-help` | POST | Solicita sugestões da IA para resolução de um ticket. | Bearer Token |
| `/v1/chat-tickets` | POST | Responde a perguntas gerais sobre a lista de tickets ativos fornecidos. | Bearer Token |
| `/docs` | GET | Documentação Swagger automática gerada pelo FastAPI. | Nenhuma |

---

## 7. Instruções para Instalação e Execução

### Opção A: Execução via Script Integrado (Recomendado)
Execute os scripts disponíveis na raiz do projeto:
- **No Windows**: Dê dois cliques em `start.bat`
- **No Linux/macOS**: Execute `./start.sh`

Estes scripts instalarão as dependências para ambos os serviços (Django e FastAPI) e inicializarão os dois servidores de forma paralela.

### Opção B: Execução Manual

#### Passo 1: Preparar e Executar o ERP Django (Porta 8000)
1. Crie o ambiente virtual e ative-o:
   ```bash
   python -m venv venv
   # No Linux/macOS:
   source venv/bin/activate
   # No Windows (CMD/PowerShell):
   .\venv\Scripts\activate
   ```
2. Instalar dependências:
   ```bash
   pip install -r requirements.txt
   ```
3. Executar migrações do banco de dados:
   ```bash
   python manage.py migrate
   ```
4. Iniciar o servidor Django:
   ```bash
   python manage.py runserver
   ```

#### Passo 2: Preparar e Executar a API de IA FastAPI (Porta 8001)
1. Abra outro terminal e acesse a pasta `ai_api`:
   ```bash
   cd ai_api
   ```
2. Crie e ative o ambiente virtual para a API:
   ```bash
   python -m venv venv
   # No Linux/macOS:
   source venv/bin/activate
   # No Windows (CMD/PowerShell):
   .\venv\Scripts\activate
   ```
3. Instale as dependências da API de IA:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure o arquivo `.env` preenchendo a variável `GEMINI_API_KEY`:
   ```bash
   # Crie o .env a partir do .env de exemplo
   cp .env.example .env (ou renomeie manualmente)
   ```
5. Inicie o servidor FastAPI:
   ```bash
   uvicorn main:app --port 8001 --reload
   ```
