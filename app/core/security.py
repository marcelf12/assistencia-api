"""
Funções de segurança: hash de senha e tokens JWT.

- Senhas NUNCA são guardadas em texto puro. Guardamos um "hash" (resultado
  irreversível). Na hora do login, comparamos o hash da senha digitada com o
  hash guardado.
- O JWT (JSON Web Token) é um "crachá" assinado que o usuário recebe ao logar
  e apresenta nas próximas requisições para provar quem é.
"""
from datetime import datetime, timedelta, timezone

from jose import jwt, JWTError
from passlib.context import CryptContext

from app.core.config import settings

# Contexto de hashing usando bcrypt (algoritmo robusto e padrão de mercado).
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_senha(senha: str) -> str:
    """Transforma a senha em texto puro num hash seguro para guardar."""
    return pwd_context.hash(senha)


def verificar_senha(senha_pura: str, senha_hash: str) -> bool:
    """Confere se a senha digitada bate com o hash guardado."""
    return pwd_context.verify(senha_pura, senha_hash)


def criar_token_acesso(dados: dict) -> str:
    """
    Cria um token JWT assinado. Dentro dele colocamos os 'dados' (ex: id e
    perfil do usuário) e uma data de expiração. A assinatura usa a SECRET_KEY,
    então ninguém consegue forjar um token sem conhecê-la.
    """
    to_encode = dados.copy()
    expira = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    to_encode.update({"exp": expira})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decodificar_token(token: str) -> dict | None:
    """
    Valida e abre um token. Se a assinatura for inválida ou estiver expirado,
    retorna None (a rota protegida então recusa o acesso).
    """
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except JWTError:
        return None
