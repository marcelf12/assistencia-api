"""Controller do módulo ordens. Monta a cadeia de dependências da OS."""
from sqlalchemy.orm import Session

from app.modules.ordens.repository import OrdemRepository
from app.modules.ordens.service import OrdemService
from app.modules.ordens.schema import (
    OrdemCriar, AtribuirTecnico, AtualizarStatus, AdicionarPeca, OrdemDetalhada
)
from app.modules.auth.repository import UsuarioRepository
from app.modules.pecas.repository import PecaRepository
from app.modules.pecas.service import PecaService


class OrdemController:
    def __init__(self, db: Session):
        # A OS depende de usuários (técnicos) e de peças (estoque),
        # então montamos os três services/repositories aqui.
        peca_service = PecaService(PecaRepository(db))
        self.service = OrdemService(
            repo=OrdemRepository(db),
            usuario_repo=UsuarioRepository(db),
            peca_service=peca_service,
        )

    def criar(self, dados: OrdemCriar):
        return self._montar_resposta(self.service.criar(dados))

    def listar(self):
        return [self._montar_resposta(o) for o in self.service.listar()]

    def buscar(self, ordem_id: int):
        return self._montar_resposta(self.service.buscar(ordem_id))

    def atribuir_tecnico(self, ordem_id: int, dados: AtribuirTecnico):
        return self._montar_resposta(self.service.atribuir_tecnico(ordem_id, dados))

    def atualizar_status(self, ordem_id: int, dados: AtualizarStatus):
        return self._montar_resposta(self.service.atualizar_status(ordem_id, dados))

    def adicionar_peca(self, ordem_id: int, dados: AdicionarPeca):
        return self._montar_resposta(self.service.adicionar_peca(ordem_id, dados))

    def _montar_resposta(self, ordem) -> OrdemDetalhada:
        """Converte a ordem para o schema de resposta, incluindo tempo calculado."""
        resposta = OrdemDetalhada.model_validate(ordem)
        resposta.tempo_atendimento_horas = self.service.calcular_tempo_horas(ordem)
        return resposta
