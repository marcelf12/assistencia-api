"""Router do módulo ordens."""
from fastapi import APIRouter, Depends, status

from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import obter_usuario_atual, exigir_perfis
from app.modules.ordens.controller import OrdemController
from app.modules.ordens.schema import (
    OrdemCriar, AtribuirTecnico, AtualizarStatus, AdicionarPeca, OrdemDetalhada
)
from app.modules.auth.model import Usuario
from app.shared.enums import PerfilUsuario

router = APIRouter(prefix="/ordens", tags=["Ordens de Serviço"])


@router.post("", response_model=OrdemDetalhada, status_code=status.HTTP_201_CREATED)
def abrir_ordem(
    dados: OrdemCriar,
    db: Session = Depends(get_db),
    _: Usuario = Depends(exigir_perfis(PerfilUsuario.ADMIN, PerfilUsuario.ATENDENTE)),
):
    return OrdemController(db).criar(dados)


@router.get("", response_model=list[OrdemDetalhada])
def listar_ordens(
    db: Session = Depends(get_db),
    _: Usuario = Depends(obter_usuario_atual),
):
    return OrdemController(db).listar()


@router.get("/{ordem_id}", response_model=OrdemDetalhada)
def buscar_ordem(
    ordem_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(obter_usuario_atual),
):
    return OrdemController(db).buscar(ordem_id)


@router.patch("/{ordem_id}/tecnico", response_model=OrdemDetalhada)
def atribuir_tecnico(
    ordem_id: int,
    dados: AtribuirTecnico,
    db: Session = Depends(get_db),
    _: Usuario = Depends(exigir_perfis(PerfilUsuario.ADMIN, PerfilUsuario.ATENDENTE)),
):
    return OrdemController(db).atribuir_tecnico(ordem_id, dados)


@router.patch("/{ordem_id}/status", response_model=OrdemDetalhada)
def atualizar_status(
    ordem_id: int,
    dados: AtualizarStatus,
    db: Session = Depends(get_db),
    _: Usuario = Depends(exigir_perfis(
        PerfilUsuario.ADMIN, PerfilUsuario.TECNICO, PerfilUsuario.ATENDENTE
    )),
):
    return OrdemController(db).atualizar_status(ordem_id, dados)


@router.post("/{ordem_id}/pecas", response_model=OrdemDetalhada)
def adicionar_peca(
    ordem_id: int,
    dados: AdicionarPeca,
    db: Session = Depends(get_db),
    _: Usuario = Depends(exigir_perfis(PerfilUsuario.ADMIN, PerfilUsuario.TECNICO)),
):
    return OrdemController(db).adicionar_peca(ordem_id, dados)
