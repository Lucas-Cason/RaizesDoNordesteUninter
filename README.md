# Raízes do Nordeste — API

API RESTful desenvolvida com **FastAPI + PostgreSQL** para o sistema de gestão da Rede Raízes do Nordeste.

## Tecnologias

- Python 3.11+
- FastAPI
- SQLAlchemy (ORM)
- PostgreSQL
- Alembic (migrations)
- JWT (autenticação)
- Pydantic (validação)

## Como rodar

### 1. Clone o repositório
```bash
git clone https://github.com/SEU_USUARIO/raizes-do-nordeste-api.git
cd raizes-do-nordeste-api
```

### 2. Crie o ambiente virtual
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

### 3. Instale as dependências
```bash
pip install -r requirements.txt
```

### 4. Configure as variáveis de ambiente
```bash
cp .env.example .env
# Edite o .env com suas credenciais do PostgreSQL
```

### 5. Rode a aplicação
```bash
uvicorn app.main:app --reload
```

### 6. Acesse a documentação
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Endpoints principais

| Método | Rota | Descrição |
|--------|------|-----------|
| POST | `/clientes/cadastro` | Cadastro com consentimento LGPD |
| POST | `/clientes/login` | Login e geração de token JWT |
| DELETE | `/clientes/minha-conta` | Exclusão/anonimização (LGPD) |
| GET | `/produtos/{unidade_id}` | Cardápio da unidade |
| POST | `/pedidos` | Criar pedido |
| GET | `/pedidos/{id}/status` | Status do pedido |
| PATCH | `/pedidos/{id}/cancelar` | Cancelar pedido |
| POST | `/pagamentos/solicitar` | Solicitar pagamento |
| PATCH | `/pagamentos/{id}/confirmar` | Webhook de confirmação |
| GET | `/fidelidade/{cliente_id}` | Consultar pontos |
| GET | `/relatorios/vendas/{unidade_id}` | Relatório de vendas |

## Rodar testes
```bash
pip install -r requirements-test.txt
pytest -v
pytest --cov=app tests/
```

## Projeto acadêmico

Desenvolvido como Projeto Multidisciplinar — UNINTER 2026.
