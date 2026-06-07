"""Repository do módulo clientes: acesso ao banco."""
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.modules.clientes.model import Cliente


class ClienteRepository:
    def __init__(self, db: Session):
        self.db = db

    def criar(self, cliente: Cliente) -> Cliente:
        self.db.add(cliente)
        self.db.commit()
        self.db.refresh(cliente)
        return cliente

    def buscar_por_id(self, cliente_id: int) -> Cliente | None:
        return self.db.query(Cliente).filter(Cliente.id == cliente_id).first()

    def buscar_por_cpf(self, cpf: str) -> Cliente | None:
        return self.db.query(Cliente).filter(Cliente.cpf == cpf).first()

    def listar(self, termo: str | None = None) -> list[Cliente]:
        """
        Lista clientes. Se um termo de busca for passado, filtra por nome,
        CPF, e-mail ou telefone (busca parcial, sem diferenciar maiúsculas).
        """
        query = self.db.query(Cliente)
        if termo:
            like = f"%{termo}%"
            query = query.filter(
                or_(
                    Cliente.nome.ilike(like),
                    Cliente.cpf.ilike(like),
                    Cliente.email.ilike(like),
                    Cliente.telefone.ilike(like),
                )
            )
        return query.all()

    def atualizar(self, cliente: Cliente) -> Cliente:
        self.db.commit()
        self.db.refresh(cliente)
        return cliente
