from fastapi import FastAPI
from app.database import Base, engine
from app.routers import clientes, produtos, pedidos, pagamentos, fidelidade, relatorios

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Raízes do Nordeste API",
    description="Sistema de gestão para a rede de lanchonetes Raízes do Nordeste",
    version="1.0.0"
)

app.include_router(clientes.router)
app.include_router(produtos.router)
app.include_router(pedidos.router)
app.include_router(pagamentos.router)
app.include_router(fidelidade.router)
app.include_router(relatorios.router)


@app.get("/", tags=["Health"])
def root():
    return {"mensagem": "API Raízes do Nordeste funcionando!", "versao": "1.0.0"}
