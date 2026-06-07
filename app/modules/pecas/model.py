"""Models (tabelas) de Peça e de Movimentação de Estoque."""
from sqlalchemy import Column, Integer, String, Float, DateTime, Enum, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime, timezone

from app.core.database import Base
from app.shared.enums import TipoMovimentacaoEstoque


class Peca(Base):
    __tablename__ = "pecas"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, nullable=False, index=True)
    codigo = Column(String, unique=True, nullable=False, index=True)
    descricao = Column(String, nullable=True)
    preco = Column(Float, nullable=False, default=0.0)
    estoque = Column(Integer, nullable=False, default=0)
    criado_em = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    movimentacoes = relationship("MovimentacaoEstoque", back_populates="peca")


class MovimentacaoEstoque(Base):
    """Histórico de toda entrada/saída de estoque de uma peça."""
    __tablename__ = "movimentacoes_estoque"

    id = Column(Integer, primary_key=True, index=True)
    peca_id = Column(Integer, ForeignKey("pecas.id"), nullable=False)
    tipo = Column(Enum(TipoMovimentacaoEstoque), nullable=False)
    quantidade = Column(Integer, nullable=False)
    estoque_resultante = Column(Integer, nullable=False)
    observacao = Column(Text, nullable=True)
    criado_em = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    peca = relationship("Peca", back_populates="movimentacoes")
