"""
Configuração da conexão com o banco de dados (SQLAlchemy).

Três peças nascem aqui:

1. engine  -> o "motor" que sabe FALAR com o banco (abre a conexão real).
2. SessionLocal -> uma fábrica de "sessões". Uma sessão é uma conversa
   temporária com o banco: dentro dela você faz consultas e gravações, e
   no fim ela é fechada. Cada requisição HTTP usa a sua própria sessão.
3. Base -> a classe-mãe da qual todos os nossos models (tabelas) herdam.
   É assim que o SQLAlchemy sabe quais tabelas existem.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.core.config import settings

# O engine: abre a conexão com o banco apontado em DATABASE_URL.
# O argumento check_same_thread só é necessário no SQLite (ele é restritivo
# quanto a usar a mesma conexão em threads diferentes; o FastAPI precisa disso).
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False},  # específico do SQLite
)

# A fábrica de sessões. Toda vez que chamamos SessionLocal(), ganhamos uma
# nova sessão independente.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# A base que todos os models vão herdar.
Base = declarative_base()


def get_db():
    """
    Fornece uma sessão de banco para uma requisição e garante que ela seja
    fechada no final, mesmo se der erro.

    Isto é uma "dependência" do FastAPI: cada rota que precisar do banco vai
    pedir `db = Depends(get_db)`, e o FastAPI executa esta função, entrega a
    sessão, e ao terminar a requisição roda o que está depois do `yield`
    (o fechamento). É o padrão de injeção de dependência.
    """
    db = SessionLocal()
    try:
        yield db          # entrega a sessão para quem pediu
    finally:
        db.close()        # sempre fecha, aconteça o que acontecer
