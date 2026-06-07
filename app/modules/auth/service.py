"""Service do módulo auth: regras de cadastro de usuário e login."""
from fastapi import HTTPException, status

from app.modules.auth.model import Usuario
from app.modules.auth.repository import UsuarioRepository
from app.modules.auth.schema import UsuarioCriar, LoginEntrada
from app.core.security import hash_senha, verificar_senha, criar_token_acesso


class AuthService:
    def __init__(self, repo: UsuarioRepository):
        self.repo = repo

    def registrar(self, dados: UsuarioCriar) -> Usuario:
        # Regra: não pode haver dois usuários com o mesmo e-mail.
        if self.repo.buscar_por_email(dados.email):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Já existe um usuário com este e-mail",
            )
        usuario = Usuario(
            nome=dados.nome,
            email=dados.email,
            senha_hash=hash_senha(dados.senha),  # nunca guardamos a senha pura
            perfil=dados.perfil,
        )
        return self.repo.criar(usuario)

    def login(self, dados: LoginEntrada) -> str:
        usuario = self.repo.buscar_por_email(dados.email)
        # Mensagem genérica de propósito: não revelar se o e-mail existe.
        if not usuario or not verificar_senha(dados.senha, usuario.senha_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="E-mail ou senha inválidos",
            )
        if not usuario.ativo:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Usuário inativo",
            )
        # O token carrega o id e o perfil, usados depois para proteger rotas.
        return criar_token_acesso({"sub": str(usuario.id), "perfil": usuario.perfil.value})
