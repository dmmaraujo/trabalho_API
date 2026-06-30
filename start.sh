#!/bin/bash

# Nome do diretório do ambiente virtual
VENV_DIR="venv"

echo "=== Iniciando ERP UFG + Microsserviço de IA ==="

# 1. Verifica se a venv existe, se não, cria
if [ ! -d "$VENV_DIR" ]; then
    echo "Ambiente virtual não encontrado. Criando..."
    python3 -m venv $VENV_DIR
fi
echo "Ativando ambiente virtual..."
source $VENV_DIR/bin/activate

# 2. Instala dependências do ERP e do Microsserviço de IA
echo "Instalando dependências do ERP..."
pip install -r requirements.txt
echo "Instalando dependências do Serviço de IA..."
pip install -r ai_api/requirements.txt

# 3. Executa migrações do Django
echo "Verificando migrações..."
python manage.py migrate

# 4. Verifica se o .env existe na pasta ai_api e cria se necessário
if [ ! -f "ai_api/.env" ]; then
    echo "[ATENÇÃO] Arquivo ai_api/.env não encontrado!"
    echo "Criando um .env padrão..."
    echo "GEMINI_API_KEY=" > ai_api/.env
    echo "JWT_SECRET_KEY=erp-ufg-super-secret-key-12345" >> ai_api/.env
    echo "API_TOKEN=erp-ufg-static-token-998877" >> ai_api/.env
    echo "[IMPORTANTE] Lembre-se de abrir o arquivo ai_api/.env e preencher a sua GEMINI_API_KEY!"
fi

# 5. Inicia o Serviço de IA (FastAPI) em background na porta 8001
echo "Iniciando Serviço de IA (FastAPI) na porta 8001..."
cd ai_api
uvicorn main:app --host 127.0.0.1 --port 8001 --reload > ../ai_api.log 2>&1 &
AI_API_PID=$!
cd ..

# Função para parar a API de IA quando o script do Django for encerrado
cleanup() {
    echo "Encerrando o Serviço de IA (PID: $AI_API_PID)..."
    kill $AI_API_PID
    exit 0
}
trap cleanup SIGINT SIGTERM

# 6. Abre o browser em segundo plano (espera 2 segundos para o servidor subir)
(sleep 2 && python3 -m webbrowser http://127.0.0.1:8000/) &

# 7. Inicia o servidor Django
echo "Iniciando servidor Django em http://127.0.0.1:8000/"
python manage.py runserver 127.0.0.1:8000

