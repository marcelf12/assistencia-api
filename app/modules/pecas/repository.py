"""Repository do módulo pecas: acesso ao banco para peças e movimentações."""
from sqlalchemy.orm import Session

from app.modules.pecas.model import Peca, MovimentacaoEstoque


class PecaRepository:
    def __init__(self, db: Session):
        self.db = db

    def criar(self, peca: Peca) -> Peca:
        self.db.add(peca)
        self.db.commit()
        self.db.refresh(peca)
        return peca

    def buscar_por_id(self, peca_id: int) -> Peca | None:
        return self.db.query(Peca).filter(Peca.id == peca_id).first()

    def buscar_por_codigo(self, codigo: str) -> Peca | None:
        return self.db.query(Peca).filter(Peca.codigo == codigo).first()

    def listar(self) -> list[Peca]:
        return self.db.query(Peca).all()

    def salvar(self, peca: Peca) -> Peca:
        self.db.commit()
        self.db.refresh(peca)
        return peca

    def registrar_movimentacao(self, mov: MovimentacaoEstoque) -> MovimentacaoEstoque:
        self.db.add(mov)
        self.db.commit()
        self.db.refresh(mov)
        return mov

    def listar_movimentacoes(self, peca_id: int) -> list[MovimentacaoEstoque]:
        return (
            self.db.query(MovimentacaoEstoque)
            .filter(MovimentacaoEstoque.peca_id == peca_id)
            .all()
        )
