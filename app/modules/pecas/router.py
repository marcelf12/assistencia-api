"""Router do módulo pecas."""
from fastapi import APIRouter, Depends, status

from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import obter_usuario_atual, exigir_perfis
from app.modules.pecas.controller import PecaController
from app.modules.pecas.schema import (
    PecaCriar, PecaAtualizar, PecaResposta, MovimentarEstoque
)
from app.modules.auth.model import Usuario
from app.shared.enums import PerfilUsuario

router = APIRouter(prefix="/pecas", tags=["Peças"])


@router.post("", response_model=PecaResposta, status_code=status.HTTP_201_CREATED)
def criar_peca(
    dados: PecaCriar,
    db: Session = Depends(get_db),
    _: Usuario = Depends(exigir_perfis(PerfilUsuario.ADMIN)),
):
    return PecaController(db).criar(dados)


@router.get("", response_model=list[PecaResposta])
def listar_pecas(
    db: Session = Depends(get_db),
    _: Usuario = Depends(obter_usuario_atual),
):
    return PecaController(db).listar()


@router.get("/{peca_id}", response_model=PecaResposta)
def buscar_peca(
    peca_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(obter_usuario_atual),
):
    return PecaController(db).buscar(peca_id)


@router.put("/{peca_id}", response_model=PecaResposta)
def atualizar_peca(
    peca_id: int,
    dados: PecaAtualizar,
    db: Session = Depends(get_db),
    _: Usuario = Depends(exigir_perfis(PerfilUsuario.ADMIN)),
):
    return PecaController(db).atualizar(peca_id, dados)


@router.post("/{peca_id}/movimentar", response_model=PecaResposta)
def movimentar_estoque(
    peca_id: int,
    dados: MovimentarEstoque,
    db: Session = Depends(get_db),
    _: Usuario = Depends(exigir_perfis(PerfilUsuario.ADMIN, PerfilUsuario.TECNICO)),
):
    """Registra entrada ou saída de estoque de uma peça."""
    return PecaController(db).movimentar(peca_id, dados)
