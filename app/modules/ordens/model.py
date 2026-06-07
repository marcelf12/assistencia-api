"""Models (tabelas) do módulo de Ordens de Serviço."""
from sqlalchemy import (
    Column, Integer, String, Text, DateTime, Enum, ForeignKey
)
from sqlalchemy.orm import relationship
from datetime import datetime, timezone

from app.core.database import Base
from app.shared.enums import StatusOrdem, PrioridadeOrdem


class OrdemServico(Base):
    __tablename__ = "ordens_servico"

    id = Column(Integer, primary_key=True, index=True)
    numero = Column(String, unique=True, nullable=False, index=True)

    cliente_id = Column(Integer, ForeignKey("clientes.id"), nullable=False)
    tecnico_id = Column(Integer, ForeignKey("usuarios.id"), nullable=True)

    equipamento = Column(String, nullable=False)
    descricao_problema = Column(Text, nullable=False)
    status = Column(Enum(StatusOrdem), nullable=False, default=StatusOrdem.ABERTA)
    prioridade = Column(Enum(PrioridadeOrdem), nullable=False, default=PrioridadeOrdem.MEDIA)

    motivo_cancelamento = Column(Text, nullable=True)

    data_abertura = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    data_conclusao = Column(DateTime, nullable=True)
    prazo = Column(DateTime, nullable=True)  # usado no relatório de OS em atraso

    cliente = relationship("Cliente", back_populates="ordens")
    tecnico = relationship("Usuario", back_populates="ordens")
    historico = relationship(
        "HistoricoStatus", back_populates="ordem", cascade="all, delete-orphan"
    )
    pecas = relationship(
        "OrdemPeca", back_populates="ordem", cascade="all, delete-orphan"
    )


class HistoricoStatus(Base):
    """Registra cada mudança de status de uma ordem (auditoria)."""
    __tablename__ = "historico_status"

    id = Column(Integer, primary_key=True, index=True)
    ordem_id = Column(Integer, ForeignKey("ordens_servico.id"), nullable=False)
    status_anterior = Column(Enum(StatusOrdem), nullable=True)
    status_novo = Column(Enum(StatusOrdem), nullable=False)
    observacao = Column(Text, nullable=True)
    criado_em = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    ordem = relationship("OrdemServico", back_populates="historico")


class OrdemPeca(Base):
    """Tabela de ligação: quais peças (e quantas) foram usadas numa ordem."""
    __tablename__ = "ordem_pecas"

    id = Column(Integer, primary_key=True, index=True)
    ordem_id = Column(Integer, ForeignKey("ordens_servico.id"), nullable=False)
    peca_id = Column(Integer, ForeignKey("pecas.id"), nullable=False)
    quantidade = Column(Integer, nullable=False, default=1)

    ordem = relationship("OrdemServico", back_populates="pecas")
    peca = relationship("Peca")
