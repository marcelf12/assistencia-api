"""Controller do módulo pecas."""
from sqlalchemy.orm import Session

from app.modules.pecas.repository import PecaRepository
from app.modules.pecas.service import PecaService
from app.modules.pecas.schema import PecaCriar, PecaAtualizar, MovimentarEstoque


class PecaController:
    def __init__(self, db: Session):
        self.service = PecaService(PecaRepository(db))

    def criar(self, dados: PecaCriar):
        return self.service.criar(dados)

    def listar(self):
        return self.service.listar()

    def buscar(self, peca_id: int):
        return self.service.buscar(peca_id)

    def atualizar(self, peca_id: int, dados: PecaAtualizar):
        return self.service.atualizar(peca_id, dados)

    def movimentar(self, peca_id: int, dados: MovimentarEstoque):
        return self.service.movimentar(peca_id, dados)
