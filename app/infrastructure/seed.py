from datetime import date
from app.infrastructure.database import SessionLocal, Base, engine
from app.infrastructure.models.orm_models import Unidade, Produto, ProdutoUnidade, Usuario
from app.infrastructure.auth import hash_senha
from app.domain.enums import PerfilUsuario


def run_seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(Unidade).first():
            print("Seed já aplicado — abortando para evitar duplicidade.")
            return

        unidade = Unidade(
            nome="Raízes do Nordeste — Recife Centro",
            cidade="Recife", estado="PE",
            endereco="Rua da Aurora, 100",
            tipo="completa", ativo=True
        )
        db.add(unidade)
        db.flush()

        produto1 = Produto(
            nome="Tapioca de Queijo Coalho", categoria="Tapioca",
            preco_base=18.90, sazonal=False
        )
        produto2 = Produto(
            nome="Bolo de Macaxeira", categoria="Bolo",
            preco_base=12.50, sazonal=False
        )
        produto3 = Produto(
            nome="Canjica Junina", categoria="Sazonal",
            preco_base=9.90, sazonal=True,
            disponivel_de=date(2026, 6, 1), disponivel_ate=date(2026, 7, 15)
        )
        db.add_all([produto1, produto2, produto3])
        db.flush()

        db.add_all([
            ProdutoUnidade(produto_id=produto1.id, unidade_id=unidade.id,
                          preco_local=18.90, disponivel=True, estoque=50),
            ProdutoUnidade(produto_id=produto2.id, unidade_id=unidade.id,
                          preco_local=12.50, disponivel=True, estoque=30),
            ProdutoUnidade(produto_id=produto3.id, unidade_id=unidade.id,
                          preco_local=9.90, disponivel=True, estoque=20),
        ])

        db.add(Usuario(
            unidade_id=None, nome="Admin Matriz",
            email="admin@raizesdonordeste.com",
            senha_hash=hash_senha("Admin@123"),
            perfil=PerfilUsuario.ADMIN
        ))
        db.add(Usuario(
            unidade_id=unidade.id, nome="Gerente Recife Centro",
            email="gerente@raizesdonordeste.com",
            senha_hash=hash_senha("Gerente@123"),
            perfil=PerfilUsuario.GERENTE
        ))
        db.add(Usuario(
            unidade_id=unidade.id, nome="Atendente Balcão",
            email="atendente@raizesdonordeste.com",
            senha_hash=hash_senha("Atendente@123"),
            perfil=PerfilUsuario.ATENDENTE
        ))

        db.commit()
        print(f"Seed aplicado com sucesso. ID da unidade: {unidade.id}")
        print(f"ID produto 1 (Tapioca): {produto1.id}")
        print(f"ID produto 2 (Bolo): {produto2.id}")
        print("Usuários: admin@raizesdonordeste.com / Admin@123")
        print("           gerente@raizesdonordeste.com / Gerente@123")
        print("           atendente@raizesdonordeste.com / Atendente@123")
    finally:
        db.close()


if __name__ == "__main__":
    run_seed()
