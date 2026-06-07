"""
Dependencies de autenticação e autorização.

- obter_usuario_atual: lê o token JWT do cabeçalho, valida, e devolve o
  usuário logado. Rotas que dependem disso ficam automaticamente protegidas.
- exigir_perfis: gera uma dependência que só deixa passar usuários com um
  dos perfis informados (controle de acesso por perfil).
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decodificar_token
from app.modules.auth.model import Usuario
from app.modules.auth.repository import UsuarioRepository
from app.shared.enums import PerfilUsuario

# Diz ao FastAPI que o token vem como "Bearer <token>" e que o login é em /auth/login.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


def obter_usuario_atual(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> Usuario:
    credenciais_invalidas = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Não autenticado ou token inválido",
        headers={"WWW-Authenticate": "Bearer"},
    )
    payload = decodificar_token(token)
    if payload is None:
        raise credenciais_invalidas

    usuario_id = payload.get("sub")
    if usuario_id is None:
        raise credenciais_invalidas

    usuario = UsuarioRepository(db).buscar_por_id(int(usuario_id))
    if usuario is None or not usuario.ativo:
        raise credenciais_invalidas
    return usuario


def exigir_perfis(*perfis: PerfilUsuario):
    """
    Fábrica de dependência de autorização. Uso na rota:
        Depends(exigir_perfis(PerfilUsuario.ADMIN))
    """
    def verificador(usuario: Usuario = Depends(obter_usuario_atual)) -> Usuario:
        if usuario.perfil not in perfis:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Você não tem permissão para esta ação",
            )
        return usuario
    return verificador
