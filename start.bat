@echo off
set VENV_DIR=venv

echo === Iniciando ERP UFG + Microsservico de IA ===

:: 1. Verifica se a venv existe
if not exist %VENV_DIR% (
    echo Ambiente virtual nao encontrado. Criando...
    python -m venv %VENV_DIR%
)
echo Ativando ambiente virtual...
call %VENV_DIR%\Scripts\activate

:: 2. Instala dependencias do ERP e do Microsservico de IA
echo Instalando dependencias do ERP...
pip install -r requirements.txt
echo Instalando dependencias do Servico de IA...
pip install -r ai_api\requirements.txt

:: 3. Executa migracoes do Django
echo Verificando migracoes do banco...
python manage.py migrate

:: 4. Verifica se o .env existe na pasta ai_api e cria se necessario
if not exist "ai_api\.env" (
    echo [ATENCAO] Arquivo ai_api\.env nao encontrado!
    echo Criando um .env padrao a partir do template...
    echo GEMINI_API_KEY=> "ai_api\.env"
    echo JWT_SECRET_KEY=erp-ufg-super-secret-key-12345>> "ai_api\.env"
    echo API_TOKEN=erp-ufg-static-token-998877>> "ai_api\.env"
    echo [IMPORTANTE] Lembre-se de abrir o arquivo ai_api\.env e preencher a sua GEMINI_API_KEY!
)

:: 5. Inicia o Servico de IA (FastAPI) em uma nova janela de terminal
echo Iniciando Servico de IA (FastAPI) na porta 8001...
start "ERP-UFG - API de IA" cmd /k "call venv\Scripts\activate && cd ai_api && uvicorn main:app --host 127.0.0.1 --port 8001"

:: 6. Abre o navegador no ERP Django
echo Abrindo o navegador em http://127.0.0.1:8000/
start http://127.0.0.1:8000/

:: 7. Inicia o servidor Django no console atual
echo Iniciando servidor Django na porta 8000...
python manage.py runserver 127.0.0.1:8000

