import os
import logging
from typing import Optional
from fastapi import FastAPI, HTTPException, Depends, Security
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from jose import jwt, JWTError
import httpx
from dotenv import load_dotenv

load_dotenv()

# Logger setup
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("ai_api")

# Configs
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "erp-ufg-super-secret-key-12345")
ALGORITHM = "HS256"
API_TOKEN = os.getenv("API_TOKEN", "erp-ufg-static-token-998877")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

app = FastAPI(
    title="ERP UFG AI Service",
    summary="Microserviço de Inteligência Artificial para auxílio em resoluções de tickets",
    version="1.0",
    contact={"name": "Equipe de Engenharia", "email": "admin@erp-ufg.com"},
)

# CORS setup (Allow requests from the Django app running on port 8000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8000", "http://127.0.0.1:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer()

def get_current_user(credentials: HTTPAuthorizationCredentials = Security(security)):
    token = credentials.credentials
    # We support either JWT decoding or a static API token fallback for simplicity
    if token == API_TOKEN:
        return {"user": "django_system", "auth": "static"}
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError as e:
        logger.error(f"Erro na validação do token JWT: {str(e)}")
        raise HTTPException(
            status_code=401,
            detail="Token inválido ou expirado. Use o JWT correto ou o token estático configurado."
        )

# Input Pydantic Model
class TicketHelpRequest(BaseModel):
    ticket_number: str = Field(..., example="INC-2026-0001")
    client_name: str = Field(..., example="Cliente Exemplo LTDA")
    solicitante: str = Field(..., example="João Silva")
    tipo: str = Field(..., example="incident")
    categoria: str = Field(..., example="Erro no banco de dados")
    titulo: str = Field(..., example="Lentidão extrema ao salvar registros")
    descricao: str = Field(..., example="Sempre que tentamos salvar um novo cliente o sistema trava por 30 segundos.")
    prioridade: str = Field(..., example="high")

# Output Pydantic Model
class TicketHelpResponse(BaseModel):
    ticket_number: str
    suggestion: str
    model_used: str

class TicketContext(BaseModel):
    ticket_number: str
    client_name: str
    solicitante: str
    tipo: str
    categoria: str
    titulo: str
    descricao: str
    prioridade: str
    status: str
    data_abertura: str

class ChatTicketsRequest(BaseModel):
    query: str = Field(..., example="Quantos tickets críticos nós temos?")
    tickets: list[TicketContext]

class ChatTicketsResponse(BaseModel):
    response: str
    model_used: str

@app.post(
    "/v1/ticket-help",
    response_model=TicketHelpResponse,
    summary="Solicita sugestões da IA para resolução de um ticket",
    description="Envia os detalhes do ticket para o Gemini 3.5 Flash e retorna recomendações passo a passo."
)
async def get_ticket_help(
    request: TicketHelpRequest,
    current_user: dict = Depends(get_current_user)
):
    logger.info(f"Recebida solicitação de ajuda para o ticket {request.ticket_number} por {current_user.get('user', 'desconhecido')}")
    
    if not GEMINI_API_KEY:
        logger.error("Chave de API do Gemini (GEMINI_API_KEY) não configurada.")
        raise HTTPException(status_code=500, detail="Chave de API do Gemini não configurada no servidor de IA.")
    
    # Prompt engineering
    prompt = f"""
Você é um especialista em suporte técnico de TI de nível sênior.
Analise o seguinte ticket de suporte e forneça uma sugestão clara, prática e passo a passo de como o técnico pode resolver a demanda.

Detalhes do Ticket:
- Número do Ticket: {request.ticket_number}
- Cliente: {request.client_name}
- Solicitante: {request.solicitante}
- Tipo: {request.tipo}
- Categoria: {request.categoria}
- Título: {request.titulo}
- Descrição: {request.descricao}
- Prioridade: {request.prioridade}

Por favor, estruture sua resposta contendo:
1. **Análise do Problema**: Um resumo rápido do que está acontecendo e prováveis causas.
2. **Plano de Ação Recomendado**: Passos claros para diagnosticar e solucionar.
3. **Prevenção/Melhores Práticas**: Como evitar que isso aconteça novamente.

Seja objetivo e fale diretamente com o técnico responsável. Use formatação Markdown clara.
"""

    model_name = "gemini-2.5-flash"  # Gemini 2.5 Flash is the latest stable flash model (or 1.5/2.0)
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={GEMINI_API_KEY}"
    
    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": prompt
                    }
                ]
            }
        ]
    }
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(url, json=payload)
            if response.status_code != 200:
                logger.error(f"Erro na resposta do Gemini API (status {response.status_code}): {response.text}")
                raise HTTPException(status_code=502, detail=f"Erro ao se comunicar com o provedor de IA: {response.text}")
            
            data = response.json()
            # Extract generated text
            try:
                suggestion = data["candidates"][0]["content"]["parts"][0]["text"]
            except (KeyError, IndexError) as parse_err:
                logger.error(f"Erro ao analisar o JSON retornado pelo Gemini: {str(parse_err)}")
                raise HTTPException(status_code=502, detail="Resposta do provedor de IA veio em formato inesperado.")
            
            return TicketHelpResponse(
                ticket_number=request.ticket_number,
                suggestion=suggestion,
                model_used=model_name
            )
            
    except httpx.RequestError as exc:
        logger.error(f"Erro de rede ao conectar à API do Gemini: {exc}")
        raise HTTPException(status_code=503, detail="Não foi possível conectar ao serviço do Gemini.")

@app.post(
    "/v1/chat-tickets",
    response_model=ChatTicketsResponse,
    summary="Chat com dados de tickets abertos",
    description="Responde a perguntas sobre a base de dados de tickets abertos fornecida no contexto."
)
async def chat_tickets(
    request: ChatTicketsRequest,
    current_user: dict = Depends(get_current_user)
):
    logger.info(f"Recebida solicitação de chat de tickets por {current_user.get('user', 'desconhecido')}")
    
    if not GEMINI_API_KEY:
        logger.error("Chave de API do Gemini (GEMINI_API_KEY) não configurada.")
        raise HTTPException(status_code=500, detail="Chave de API do Gemini não configurada no servidor de IA.")
        
    # Format tickets context
    tickets_context = ""
    for idx, ticket in enumerate(request.tickets, 1):
        tickets_context += f"""
--- TICKET {idx} ---
Número: {ticket.ticket_number}
Cliente: {ticket.client_name}
Solicitante: {ticket.solicitante}
Tipo: {ticket.tipo}
Categoria: {ticket.categoria}
Título: {ticket.titulo}
Descrição: {ticket.descricao}
Prioridade: {ticket.prioridade}
Status: {ticket.status}
Data de Abertura: {ticket.data_abertura}
"""

    prompt = f"""
Você é um assistente de IA especialista nos sistemas de TI e ERP da UFG.
Abaixo está o conteúdo atualizado do banco de dados de tickets de suporte abertos (não concluídos):

{tickets_context}

Com base EXCLUSIVAMENTE nas informações dos tickets acima, responda à seguinte pergunta do usuário de forma clara, amigável e profissional.
Pergunta do Usuário: "{request.query}"

Se a pergunta não puder ser respondida com as informações fornecidas, ou se o usuário estiver perguntando algo genérico que não seja relacionado a esses tickets, responda de forma educada indicando que você só tem acesso aos tickets de suporte abertos listados acima.
Use formatação Markdown bem estruturada e bonita (tabelas, negritos, listas se necessário).
"""

    model_name = "gemini-2.5-flash"
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={GEMINI_API_KEY}"
    
    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": prompt
                    }
                ]
            }
        ]
    }
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(url, json=payload)
            if response.status_code != 200:
                logger.error(f"Erro na resposta do Gemini API (status {response.status_code}): {response.text}")
                raise HTTPException(status_code=502, detail=f"Erro ao se comunicar com o provedor de IA: {response.text}")
            
            data = response.json()
            try:
                text_response = data["candidates"][0]["content"]["parts"][0]["text"]
            except (KeyError, IndexError) as parse_err:
                logger.error(f"Erro ao analisar o JSON retornado pelo Gemini: {str(parse_err)}")
                raise HTTPException(status_code=502, detail="Resposta do provedor de IA veio em formato inesperado.")
            
            return ChatTicketsResponse(
                response=text_response,
                model_used=model_name
            )
            
    except httpx.RequestError as exc:
        logger.error(f"Erro de rede ao conectar à API do Gemini: {exc}")
        raise HTTPException(status_code=503, detail="Não foi possível conectar ao serviço do Gemini.")
