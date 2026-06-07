"""
Importa todos os models num lugar só.

Isso é necessário para que o SQLAlchemy "enxergue" todas as tabelas quando
formos criar o banco ou rodar migrations. Basta importar este módulo.
"""
from app.modules.auth.model import Usuario
from app.modules.clientes.model import Cliente
from app.modules.pecas.model import Peca, MovimentacaoEstoque
from app.modules.ordens.model import OrdemServico, HistoricoStatus, OrdemPeca

__all__ = [
    "Usuario",
    "Cliente",
    "Peca",
    "MovimentacaoEstoque",
    "OrdemServico",
    "HistoricoStatus",
    "OrdemPeca",
]
