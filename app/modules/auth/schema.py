"""Schemas (validação de entrada/saída) do módulo de autenticação."""
from pydantic import BaseModel, EmailStr, ConfigDict

from app.shared.enums import PerfilUsuario


class UsuarioCriar(BaseModel):
    """Dados para cadastrar um usuário."""
    nome: str
    email: EmailStr
    senha: str
    perfil: PerfilUsuario = PerfilUsuario.ATENDENTE


class UsuarioResposta(BaseModel):
    """Dados de usuário devolvidos pela API (NUNCA inclui a senha)."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    email: EmailStr
    perfil: PerfilUsuario
    ativo: bool


class LoginEntrada(BaseModel):
    email: EmailStr
    senha: str


class TokenResposta(BaseModel):
    access_token: str
    token_type: str = "bearer"
