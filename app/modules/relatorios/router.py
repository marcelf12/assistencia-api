"""Router do módulo relatorios: os 5 endpoints de consulta agregada."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import obter_usuario_atual
from app.modules.relatorios.controller import RelatorioController
from app.modules.auth.model import Usuario

router = APIRouter(prefix="/relatorios", tags=["Relatórios"])


@router.get("/ordens-por-status")
def ordens_por_status(
    db: Session = Depends(get_db),
    _: Usuario = Depends(obter_usuario_atual),
):
    return RelatorioController(db).ordens_por_status()


@router.get("/ordens-em-atraso")
def ordens_em_atraso(
    db: Session = Depends(get_db),
    _: Usuario = Depends(obter_usuario_atual),
):
    return RelatorioController(db).ordens_em_atraso()


@router.get("/tecnicos-mais-atendimentos")
def tecnicos_mais_atendimentos(
    db: Session = Depends(get_db),
    _: Usuario = Depends(obter_usuario_atual),
):
    return RelatorioController(db).tecnicos_com_mais_atendimentos()


@router.get("/pecas-mais-utilizadas")
def pecas_mais_utilizadas(
    db: Session = Depends(get_db),
    _: Usuario = Depends(obter_usuario_atual),
):
    return RelatorioController(db).pecas_mais_utilizadas()


@router.get("/tempo-medio-atendimento")
def tempo_medio_atendimento(
    db: Session = Depends(get_db),
    _: Usuario = Depends(obter_usuario_atual),
):
    return RelatorioController(db).tempo_medio_atendimento()
