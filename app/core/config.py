"""
Configurações centrais da aplicação.

Por que centralizar? Para nunca espalhar valores sensíveis (como a chave
secreta do JWT) ou ajustáveis (nome do banco, tempo de expiração do token)
pelo código. Tudo fica num lugar só, fácil de mudar e de proteger.

A classe Settings lê automaticamente de variáveis de ambiente ou de um
arquivo .env, caindo nos valores padrão definidos aqui quando não encontra.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Banco de dados: usamos SQLite (um único arquivo, zero configuração).
    DATABASE_URL: str = "sqlite:///./assistencia.db"

    # Segurança do JWT.
    # ATENÇÃO: em produção, essa chave viria de uma variável de ambiente
    # secreta. Aqui deixamos um valor padrão só para o trabalho funcionar.
    SECRET_KEY: str = "troque-esta-chave-em-producao-123456789"
    ALGORITHM: str = "HS256"            # algoritmo de assinatura do token
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60  # token vale por 1 hora

    # Diz ao pydantic para ler de um arquivo .env, se existir.
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


# Uma única instância, importada por todo o projeto.
settings = Settings()
