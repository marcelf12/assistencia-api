"""Model (tabela) de Cliente."""
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime, timezone

from app.core.database import Base


class Cliente(Base):
    __tablename__ = "clientes"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, nullable=False, index=True)
    cpf = Column(String, unique=True, nullable=False, index=True)
    telefone = Column(String, nullable=False, index=True)
    email = Column(String, nullable=False, index=True)

    # Endereço — alguns campos preenchidos automaticamente via ViaCEP.
    cep = Column(String, nullable=True)
    logradouro = Column(String, nullable=True)
    bairro = Column(String, nullable=True)
    cidade = Column(String, nullable=True)
    estado = Column(String, nullable=True)
    numero = Column(String, nullable=True)
    complemento = Column(String, nullable=True)

    criado_em = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Um cliente pode ter várias ordens de serviço.
    ordens = relationship("OrdemServico", back_populates="cliente")
