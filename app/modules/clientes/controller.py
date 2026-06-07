"""Controller do módulo clientes."""
from sqlalchemy.orm import Session

from app.modules.clientes.repository import ClienteRepository
from app.modules.clientes.service import ClienteService
from app.modules.clientes.schema import ClienteCriar, ClienteAtualizar


class ClienteController:
    def __init__(self, db: Session):
        self.service = ClienteService(ClienteRepository(db))

    def criar(self, dados: ClienteCriar):
        return self.service.criar(dados)

    def listar(self, termo: str | None = None):
        return self.service.listar(termo)

    def buscar(self, cliente_id: int):
        return self.service.buscar(cliente_id)

    def atualizar(self, cliente_id: int, dados: ClienteAtualizar):
        return self.service.atualizar(cliente_id, dados)
