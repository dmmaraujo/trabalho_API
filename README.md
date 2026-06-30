# ERP UFG - Sistema de Gestão e Serviços de TI (ITMS) com IA

Este é um projeto integrado desenvolvido para gerenciar o cadastro de clientes, chamados de suporte (ITMS) e solicitações de mudanças, com inteligência artificial acoplada de auxílio técnico.

O sistema é composto por **duas APIs (serviços)** executadas de forma paralela:
1. **ERP Principal (Django)**: Interface web, controle cadastral de clientes, gestão de tickets (ITMS), registro de mudanças e log de auditoria no banco. Roda por padrão na porta `8000`.
2. **Microsserviço de IA (FastAPI)**: Centraliza as requisições de Inteligência Artificial usando a API do **Gemini 2.5 Flash** para fornecer consultoria de tickets e chat sobre dados de suporte. Roda por padrão na porta `8001`.

---

## 🛠️ Tecnologias Utilizadas

* **Backend ERP**: Python 3.11, Django 5.2.x, SQLite, Vanilla CSS.
* **Serviço de IA**: FastAPI, Pydantic, HTTPX, JWT (python-jose), Uvicorn.
* **Modelo de IA**: Gemini 2.5 Flash (`gemini-2.5-flash` via API oficial da Google).

---

## 🚀 Como Rodar o Projeto

Você pode rodar os dois serviços juntos usando nossos scripts de automação ou manualmente.

### Opção A: Usando Scripts de Automação (Recomendado)

Antes de iniciar, certifique-se de configurar a sua chave de API da Google na pasta `ai_api` (veja a seção **Configurações da API de IA** abaixo).

* **No Windows:**
  Execute o script `start.bat` na raiz do projeto:
  ```bash
  start.bat
  ```
  Ele irá preparar o ambiente virtual, executar as migrações do banco, abrir o navegador no ERP, rodar a `ai_api` FastAPI em uma nova janela de terminal e o Django no terminal atual.

* **No Linux / macOS:**
  Execute o script `start.sh` na raiz do projeto:
  ```bash
  chmod +x start.sh
  ./start.sh
  ```
  Ele irá inicializar a `ai_api` em segundo plano (background) na porta 8001 e o servidor Django em primeiro plano (foreground) na porta 8000.

---

### Opção B: Inicialização Manual (Passo a Passo)

#### 1. Configurando e Executando o ERP (Django) - Porta 8000
1. Certifique-se de estar no diretório raiz do projeto.
2. Crie e ative o ambiente virtual:
   ```bash
   python -m venv venv
   # No Windows:
   venv\Scripts\activate
   # No Linux/macOS:
   source venv/bin/activate
   ```
3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```
4. Execute as migrações de banco de dados:
   ```bash
   python manage.py migrate
   ```
5. Inicie o servidor de desenvolvimento:
   ```bash
   python manage.py runserver 127.0.0.1:8000
   ```

#### 2. Configurando e Executando o Microsserviço de IA (FastAPI) - Porta 8001
1. Abra um novo terminal e acesse a pasta `ai_api`:
   ```bash
   cd ai_api
   ```
2. Crie e ative um ambiente virtual específico (opcional, mas recomendado):
   ```bash
   python -m venv venv
   # No Windows:
   venv\Scripts\activate
   # No Linux/macOS:
   source venv/bin/activate
   ```
3. Instale as dependências da API de IA:
   ```bash
   pip install -r requirements.txt
   ```
4. Crie o arquivo `.env` a partir do modelo `.env` existente e preencha as variáveis de ambiente necessárias (veja abaixo).
5. Inicie o servidor FastAPI usando o Uvicorn:
   ```bash
   uvicorn main:app --host 127.0.0.1 --port 8001 --reload
   ```

*Nota: Você também pode rodar o microsserviço de IA via **Docker Compose** acessando a pasta `ai_api` e executando `docker compose up --build`.*

---

## ⚙️ Configurações da API de IA (`ai_api/.env`)

Crie o arquivo `.env` dentro da pasta `ai_api` com o seguinte formato:

```env
# Chave da API do Gemini (obtenha gratuitamente em https://aistudio.google.com/)
GEMINI_API_KEY=sua_chave_aqui

# Configurações de Segurança e Autenticação entre as APIs
JWT_SECRET_KEY=erp-ufg-super-secret-key-12345
API_TOKEN=erp-ufg-static-token-998877
```

---

## 🔑 Acesso Inicial
* **URL do ERP**: `http://127.0.0.1:8000/`
* **Usuário Administrador**: `admin`
* **Senha**: `password123`

---

## 🗺️ Estrutura de Rotas e APIs

### ERP Django
* `/login/` - Tela de Login.
* `/clientes/` - CRUD de Clientes.
* `/itms/dashboard/` - Painel indicador com contagem de tickets e mudanças.
* `/itms/tickets/` - Abertura e acompanhamento de Incidentes/Requisições (possui o botão **"Ajuda IA"** no formulário para chamar o `/v1/ticket-help`).
* `/itms/tickets/chat/` - Chat interativo integrado com os tickets abertos do sistema (chama o `/v1/chat-tickets`).
* `/itms/mudancas/` - Fluxo de aprovação e agendamento de mudanças de TI.

### API de IA FastAPI (Porta 8001)
* **`/v1/ticket-help` (POST)**: Recebe os dados de um ticket e retorna um plano de resolução passo a passo. Protegido por Bearer Token.
* **`/v1/chat-tickets` (POST)**: Recebe uma pergunta e a lista de tickets abertos no contexto, retornando respostas analíticas sobre a base. Protegido por Bearer Token.
* **`/docs`**: Documentação automática OpenAPI (Swagger) da API de IA.

