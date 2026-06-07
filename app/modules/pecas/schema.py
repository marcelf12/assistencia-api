"""Schemas (validação) do módulo de Peças."""
from pydantic import BaseModel, ConfigDict, field_validator

from app.shared.enums import TipoMovimentacaoEstoque


class PecaCriar(BaseModel):
    nome: str
    codigo: str
    descricao: str | None = None
    preco: float = 0.0
    estoque: int = 0

    @field_validator("preco")
    @classmethod
    def preco_nao_negativo(cls, v: float) -> float:
        if v < 0:
            raise ValueError("Preço não pode ser negativo")
        return v

    @field_validator("estoque")
    @classmethod
    def estoque_nao_negativo(cls, v: int) -> int:
        if v < 0:
            raise ValueError("Estoque inicial não pode ser negativo")
        return v


class PecaAtualizar(BaseModel):
    nome: str | None = None
    descricao: str | None = None
    preco: float | None = None


class MovimentarEstoque(BaseModel):
    """Entrada de estoque (compra) ou ajuste."""
    tipo: TipoMovimentacaoEstoque
    quantidade: int
    observacao: str | None = None

    @field_validator("quantidade")
    @classmethod
    def quantidade_positiva(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("Quantidade deve ser maior que zero")
        return v


class PecaResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    codigo: str
    descricao: str | None = None
    preco: float
    estoque: int


class MovimentacaoResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    peca_id: int
    tipo: TipoMovimentacaoEstoque
    quantidade: int
    estoque_resultante: int
    observacao: str | None = None
