from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.infrastructure.database import Base, engine
from app.infrastructure.models import orm_models
from app.api.error_handlers import register_error_handlers

from app.api.routers import (
    auth_router, usuario_router, unidade_router, produto_router,
    pedido_router, pagamento_router, estoque_router, fidelidade_router,
    relatorio_router,
)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Raízes do Nordeste API",
    description=(
        "API REST para gestão da rede de lanchonetes Raízes do Nordeste.\n\n"
        "Arquitetura em camadas (Domain / Application / Infrastructure / API). "
        "Pagamento via gateway externo simulado (mock). "
        "Suporte a multicanalidade (canalPedido) e LGPD."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

register_error_handlers(app)

app.include_router(auth_router.router)
app.include_router(usuario_router.router)
app.include_router(unidade_router.router)
app.include_router(produto_router.router)
app.include_router(pedido_router.router)
app.include_router(pagamento_router.router)
app.include_router(estoque_router.router)
app.include_router(fidelidade_router.router)
app.include_router(relatorio_router.router)


@app.get("/", tags=["Health"])
def root():
    return {"mensagem": "Raízes do Nordeste API — online", "docs": "/docs"}
