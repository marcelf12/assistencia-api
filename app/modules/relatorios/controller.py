"""Controller do módulo relatorios."""
from sqlalchemy.orm import Session

from app.modules.ordens.repository import OrdemRepository
from app.modules.ordens.service import OrdemService
from app.modules.auth.repository import UsuarioRepository
from app.modules.pecas.repository import PecaRepository
from app.modules.pecas.service import PecaService
from app.modules.relatorios.service import RelatorioService


class RelatorioController:
    def __init__(self, db: Session):
        ordem_repo = OrdemRepository(db)
        usuario_repo = UsuarioRepository(db)
        peca_repo = PecaRepository(db)
        peca_service = PecaService(peca_repo)
        ordem_service = OrdemService(ordem_repo, usuario_repo, peca_service)
        self.service = RelatorioService(
            ordem_repo, usuario_repo, peca_repo, ordem_service
        )

    def ordens_por_status(self):
        return self.service.ordens_por_status()

    def ordens_em_atraso(self):
        return self.service.ordens_em_atraso()

    def tecnicos_com_mais_atendimentos(self):
        return self.service.tecnicos_com_mais_atendimentos()

    def pecas_mais_utilizadas(self):
        return self.service.pecas_mais_utilizadas()

    def tempo_medio_atendimento(self):
        return self.service.tempo_medio_atendimento()
