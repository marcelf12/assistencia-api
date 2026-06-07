"""Router do módulo clientes."""
from fastapi import APIRouter, Depends, status

from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import obter_usuario_atual, exigir_perfis
from app.modules.clientes.controller import ClienteController
from app.modules.clientes.schema import (
    ClienteCriar, ClienteAtualizar, ClienteResposta
)
from app.modules.auth.model import Usuario
from app.shared.enums import PerfilUsuario

router = APIRouter(prefix="/clientes", tags=["Clientes"])


@router.post("", response_model=ClienteResposta, status_code=status.HTTP_201_CREATED)
def criar_cliente(
    dados: ClienteCriar,
    db: Session = Depends(get_db),
    _: Usuario = Depends(exigir_perfis(PerfilUsuario.ADMIN, PerfilUsuario.ATENDENTE)),
):
    return ClienteController(db).criar(dados)


@router.get("", response_model=list[ClienteResposta])
def listar_clientes(
    busca: str | None = None,
    db: Session = Depends(get_db),
    _: Usuario = Depends(obter_usuario_atual),
):
    """Lista clientes. Use ?busca= para filtrar por nome, CPF, e-mail ou telefone."""
    return ClienteController(db).listar(busca)


@router.get("/{cliente_id}", response_model=ClienteResposta)
def buscar_cliente(
    cliente_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(obter_usuario_atual),
):
    return ClienteController(db).buscar(cliente_id)


@router.put("/{cliente_id}", response_model=ClienteResposta)
def atualizar_cliente(
    cliente_id: int,
    dados: ClienteAtualizar,
    db: Session = Depends(get_db),
    _: Usuario = Depends(exigir_perfis(PerfilUsuario.ADMIN, PerfilUsuario.ATENDENTE)),
):
    return ClienteController(db).atualizar(cliente_id, dados)
