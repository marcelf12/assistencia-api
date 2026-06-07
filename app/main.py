"""
Ponto de entrada da aplicação.

Cria a instância do FastAPI e registra os routers de todos os módulos.
Também define um tratador global para erros inesperados.

Para rodar:  uvicorn app.main:app --reload
"""
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.modules.auth.router import router as auth_router
from app.modules.clientes.router import router as clientes_router
from app.modules.pecas.router import router as pecas_router
from app.modules.ordens.router import router as ordens_router
from app.modules.relatorios.router import router as relatorios_router

app = FastAPI(
    title="API de Gestão de Ordens de Serviço",
    description=(
        "Sistema para assistência técnica. Gerencia clientes, ordens de "
        "serviço, peças/estoque, com autenticação JWT, perfis de acesso, "
        "integração com o ViaCEP e relatórios."
    ),
    version="1.0.0",
)


@app.get("/health", tags=["Infra"])
def health_check():
    """Rota simples para checar se a API está no ar."""
    return {"status": "ok", "mensagem": "API funcionando"}


# Tratador global: qualquer erro não previsto vira uma resposta JSON limpa,
# em vez de vazar um stack trace para o cliente.
@app.exception_handler(Exception)
async def erro_inesperado(request: Request, exc: Exception):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Ocorreu um erro interno no servidor"},
    )


# Registro dos routers de cada módulo.
app.include_router(auth_router)
app.include_router(clientes_router)
app.include_router(pecas_router)
app.include_router(ordens_router)
app.include_router(relatorios_router)
