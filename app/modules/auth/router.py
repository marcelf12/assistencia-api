"""Router do módulo auth: define as rotas de autenticação."""
from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import obter_usuario_atual, exigir_perfis
from app.modules.auth.controller import AuthController
from app.modules.auth.schema import (
    UsuarioCriar, UsuarioResposta, LoginEntrada, TokenResposta
)
from app.modules.auth.model import Usuario
from app.shared.enums import PerfilUsuario

router = APIRouter(prefix="/auth", tags=["Autenticação"])


@router.post(
    "/registrar",
    response_model=UsuarioResposta,
    status_code=status.HTTP_201_CREATED,
)
def registrar(
    dados: UsuarioCriar,
    db: Session = Depends(get_db),
    # Só um admin pode cadastrar novos usuários.
    _: Usuario = Depends(exigir_perfis(PerfilUsuario.ADMIN)),
):
    return AuthController(db).registrar(dados)


@router.post("/login", response_model=TokenResposta)
def login(
    form: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    """
    Login compatível com o padrão OAuth2 (campos username/password).
    Aqui o 'username' é o e-mail do usuário.
    """
    dados = LoginEntrada(email=form.username, senha=form.password)
    return AuthController(db).login(dados)


@router.post("/logout")
def logout(usuario: Usuario = Depends(obter_usuario_atual)):
    """
    Logout. Como o JWT é stateless (não guardado no servidor), o logout real
    acontece no cliente, que descarta o token. Esta rota confirma a ação e
    serve de gancho para uma futura lista de tokens revogados.
    """
    return {"mensagem": "Logout efetuado. Descarte o token no cliente."}


@router.get("/eu", response_model=UsuarioResposta)
def usuario_logado(usuario: Usuario = Depends(obter_usuario_atual)):
    """Retorna os dados do usuário autenticado (rota protegida)."""
    return usuario
