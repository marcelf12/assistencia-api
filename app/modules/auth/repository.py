"""Repository do módulo auth: acesso ao banco para usuários."""
from sqlalchemy.orm import Session

from app.modules.auth.model import Usuario


class UsuarioRepository:
    def __init__(self, db: Session):
        self.db = db

    def criar(self, usuario: Usuario) -> Usuario:
        self.db.add(usuario)
        self.db.commit()
        self.db.refresh(usuario)
        return usuario

    def buscar_por_email(self, email: str) -> Usuario | None:
        return self.db.query(Usuario).filter(Usuario.email == email).first()

    def buscar_por_id(self, usuario_id: int) -> Usuario | None:
        return self.db.query(Usuario).filter(Usuario.id == usuario_id).first()

    def listar(self) -> list[Usuario]:
        return self.db.query(Usuario).all()
