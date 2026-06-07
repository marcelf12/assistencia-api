"""Schemas (validação) do módulo de Ordens de Serviço."""
from datetime import datetime
from pydantic import BaseModel, ConfigDict

from app.shared.enums import StatusOrdem, PrioridadeOrdem


class OrdemCriar(BaseModel):
    cliente_id: int
    equipamento: str
    descricao_problema: str
    prioridade: PrioridadeOrdem = PrioridadeOrdem.MEDIA
    prazo: datetime | None = None


class AtribuirTecnico(BaseModel):
    tecnico_id: int


class AtualizarStatus(BaseModel):
    status: StatusOrdem
    observacao: str | None = None
    # obrigatório apenas quando o status novo for "cancelada"
    motivo_cancelamento: str | None = None


class AdicionarPeca(BaseModel):
    peca_id: int
    quantidade: int = 1


class HistoricoResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status_anterior: StatusOrdem | None = None
    status_novo: StatusOrdem
    observacao: str | None = None
    criado_em: datetime


class OrdemPecaResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    peca_id: int
    quantidade: int


class OrdemResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    numero: str
    cliente_id: int
    tecnico_id: int | None = None
    equipamento: str
    descricao_problema: str
    status: StatusOrdem
    prioridade: PrioridadeOrdem
    motivo_cancelamento: str | None = None
    data_abertura: datetime
    data_conclusao: datetime | None = None
    prazo: datetime | None = None


class OrdemDetalhada(OrdemResposta):
    """Resposta completa com histórico e peças."""
    tempo_atendimento_horas: float | None = None
    historico: list[HistoricoResposta] = []
    pecas: list[OrdemPecaResposta] = []
