# Inventário do Projeto — erp-ufg

Mapeamento realizado em 2026-05-13 pelo Scout.

## 1. Estrutura de Diretórios
- `clientes/` - Módulo de gestão de clientes (CRUD, modelos, views)
- `core/` - Configurações centrais do Django (settings, urls, wsgi)
- `itms/` - Módulo de IT Service Management (Tickets, Mudanças)
  - `application/` - Camada de aplicação (serviços)
  - `domain/` - Camada de domínio (entidades, interfaces de repositório)
  - `infrastructure/` - Camada de infraestrutura (implementação de repositórios)
  - `presentation/` - Camada de apresentação (não utilizada extensivamente, views estão no root do app)
- `static/` - Arquivos estáticos (CSS)
- `templates/` - Templates HTML (divididos por app)
- `manage.py` - CLI do Django
- `start.sh` - Script de inicialização automatizada
- `db.sqlite3` - Banco de dados local

## 2. Tecnologias
- **Linguagem Principal:** Python 3.11+
- **Framework Web:** Django (Versão mais recente via pip)
- **Banco de Dados:** SQLite
- **Front-end:** HTML/CSS puro, IMask.js (via CDN)

## 3. Pontos de Entrada
- `manage.py`: Ponto de entrada para comandos administrativos.
- `core/settings.py`: Configurações globais.
- `core/urls.py`: Roteamento raiz.
- `start.sh`: Orquestrador de ambiente e execução.

## 4. Persistência
- Modelos ORM em `clientes/models.py` e `itms/models.py`.
- Migrações presentes em ambos os apps.

## 5. Testes
- Não foram identificados frameworks de teste específicos (ex: pytest, unittest) nem arquivos de teste (`test*.py`).
- **Cobertura Estimada:** 0%
