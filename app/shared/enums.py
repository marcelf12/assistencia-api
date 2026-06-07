"""
Enums (valores fixos) usados em vários módulos.

Usar enum em vez de texto livre garante que o banco e o código só aceitem
valores válidos (ex: prioridade só pode ser uma das quatro opções).
"""
import enum


class PerfilUsuario(str, enum.Enum):
    ADMIN = "administrador"
    TECNICO = "tecnico"
    ATENDENTE = "atendente"


class StatusOrdem(str, enum.Enum):
    ABERTA = "aberta"
    EM_ANDAMENTO = "em_andamento"
    CONCLUIDA = "concluida"
    CANCELADA = "cancelada"


class PrioridadeOrdem(str, enum.Enum):
    BAIXA = "baixa"
    MEDIA = "media"
    ALTA = "alta"
    URGENTE = "urgente"


class TipoMovimentacaoEstoque(str, enum.Enum):
    ENTRADA = "entrada"
    SAIDA = "saida"
