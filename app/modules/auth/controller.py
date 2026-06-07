"""
Controller do módulo auth.

O controller monta as dependências (repository -> service) e expõe os métodos
que o router vai chamar. Ele orquestra; a regra de negócio fica no service.
"""
from sqlalchemy.orm import Session

from app.modules.auth.repository import UsuarioRepository
from app.modules.auth.service import AuthService
from app.modules.auth.schema import UsuarioCriar, LoginEntrada


class AuthController:
    def __init__(self, db: Session):
        self.service = AuthService(UsuarioRepository(db))

    def registrar(self, dados: UsuarioCriar):
        return self.service.registrar(dados)

    def login(self, dados: LoginEntrada) -> dict:
        token = self.service.login(dados)
        return {"access_token": token, "token_type": "bearer"}
