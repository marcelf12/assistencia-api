"""Repository do módulo ordens: acesso ao banco para OS e relacionados."""
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.modules.ordens.model import OrdemServico, HistoricoStatus, OrdemPeca
from app.shared.enums import StatusOrdem


class OrdemRepository:
    def __init__(self, db: Session):
        self.db = db

    def criar(self, ordem: OrdemServico) -> OrdemServico:
        self.db.add(ordem)
        self.db.commit()
        self.db.refresh(ordem)
        return ordem

    def buscar_por_id(self, ordem_id: int) -> OrdemServico | None:
        return self.db.query(OrdemServico).filter(OrdemServico.id == ordem_id).first()

    def listar(self) -> list[OrdemServico]:
        return self.db.query(OrdemServico).all()

    def salvar(self, ordem: OrdemServico) -> OrdemServico:
        self.db.commit()
        self.db.refresh(ordem)
        return ordem

    def contar_em_andamento_do_tecnico(self, tecnico_id: int) -> int:
        """Quantas OS o técnico tem em andamento (regra do máximo de 5)."""
        return (
            self.db.query(OrdemServico)
            .filter(
                OrdemServico.tecnico_id == tecnico_id,
                OrdemServico.status == StatusOrdem.EM_ANDAMENTO,
            )
            .count()
        )

    def proximo_numero(self) -> int:
        """Total de ordens já criadas (para gerar o número sequencial da OS)."""
        return self.db.query(OrdemServico).count()

    def registrar_historico(self, hist: HistoricoStatus) -> HistoricoStatus:
        self.db.add(hist)
        self.db.commit()
        self.db.refresh(hist)
        return hist

    def adicionar_peca(self, ordem_peca: OrdemPeca) -> OrdemPeca:
        self.db.add(ordem_peca)
        self.db.commit()
        self.db.refresh(ordem_peca)
        return ordem_peca

    # ---- Consultas para os relatórios ----

    def contar_por_status(self):
        return (
            self.db.query(OrdemServico.status, func.count(OrdemServico.id))
            .group_by(OrdemServico.status)
            .all()
        )

    def ordens_em_atraso(self, agora):
        """OS com prazo vencido que ainda não foram concluídas/canceladas."""
        return (
            self.db.query(OrdemServico)
            .filter(
                OrdemServico.prazo.isnot(None),
                OrdemServico.prazo < agora,
                OrdemServico.status.notin_(
                    [StatusOrdem.CONCLUIDA, StatusOrdem.CANCELADA]
                ),
            )
            .all()
        )

    def tecnicos_com_mais_atendimentos(self):
        return (
            self.db.query(
                OrdemServico.tecnico_id, func.count(OrdemServico.id).label("total")
            )
            .filter(OrdemServico.tecnico_id.isnot(None))
            .group_by(OrdemServico.tecnico_id)
            .order_by(func.count(OrdemServico.id).desc())
            .all()
        )

    def pecas_mais_utilizadas(self):
        return (
            self.db.query(
                OrdemPeca.peca_id, func.sum(OrdemPeca.quantidade).label("total")
            )
            .group_by(OrdemPeca.peca_id)
            .order_by(func.sum(OrdemPeca.quantidade).desc())
            .all()
        )

    def ordens_concluidas_com_datas(self):
        return (
            self.db.query(OrdemServico)
            .filter(
                OrdemServico.status == StatusOrdem.CONCLUIDA,
                OrdemServico.data_conclusao.isnot(None),
            )
            .all()
        )
