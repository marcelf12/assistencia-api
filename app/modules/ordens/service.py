"""
Service do módulo ordens: o coração das regras de negócio.

Regras implementadas (todas exigidas pelo enunciado):
1. OS não pode ser concluída sem técnico responsável.
2. OS concluída não pode ser editada.
3. Toda mudança de status gera registro no histórico.
4. Técnico pode ter no máximo 5 OS em andamento ao mesmo tempo.
5. Controle de prioridade (baixa/media/alta/urgente) — via enum.
6. Tempo de atendimento é calculado automaticamente.
7. OS cancelada exige motivo.
8. Peça sem estoque bloqueia o vínculo com a OS.
"""
from datetime import datetime, timezone

from fastapi import HTTPException, status

from app.modules.ordens.model import OrdemServico, HistoricoStatus, OrdemPeca
from app.modules.ordens.repository import OrdemRepository
from app.modules.ordens.schema import (
    OrdemCriar, AtribuirTecnico, AtualizarStatus, AdicionarPeca
)
from app.modules.auth.repository import UsuarioRepository
from app.modules.pecas.service import PecaService
from app.shared.enums import StatusOrdem, PerfilUsuario

MAX_ORDENS_EM_ANDAMENTO = 5


class OrdemService:
    def __init__(
        self,
        repo: OrdemRepository,
        usuario_repo: UsuarioRepository,
        peca_service: PecaService,
    ):
        self.repo = repo
        self.usuario_repo = usuario_repo
        self.peca_service = peca_service

    # ---------- criação ----------
    def criar(self, dados: OrdemCriar) -> OrdemServico:
        numero = f"OS-{self.repo.proximo_numero() + 1:05d}"
        ordem = OrdemServico(
            numero=numero,
            cliente_id=dados.cliente_id,
            equipamento=dados.equipamento,
            descricao_problema=dados.descricao_problema,
            prioridade=dados.prioridade,
            prazo=dados.prazo,
            status=StatusOrdem.ABERTA,
        )
        ordem = self.repo.criar(ordem)
        self._registrar_historico(ordem, None, StatusOrdem.ABERTA, "Ordem aberta")
        return ordem

    def buscar(self, ordem_id: int) -> OrdemServico:
        ordem = self.repo.buscar_por_id(ordem_id)
        if not ordem:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Ordem de serviço não encontrada",
            )
        return ordem

    def listar(self) -> list[OrdemServico]:
        return self.repo.listar()

    # ---------- atribuição de técnico ----------
    def atribuir_tecnico(self, ordem_id: int, dados: AtribuirTecnico) -> OrdemServico:
        ordem = self.buscar(ordem_id)
        self._garantir_editavel(ordem)

        tecnico = self.usuario_repo.buscar_por_id(dados.tecnico_id)
        if not tecnico:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Técnico não encontrado"
            )
        if tecnico.perfil != PerfilUsuario.TECNICO:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="O usuário indicado não é um técnico",
            )

        ordem.tecnico_id = tecnico.id
        return self.repo.salvar(ordem)

    # ---------- mudança de status ----------
    def atualizar_status(self, ordem_id: int, dados: AtualizarStatus) -> OrdemServico:
        ordem = self.buscar(ordem_id)

        # Regra 2: ordem concluída não pode ser editada.
        if ordem.status == StatusOrdem.CONCLUIDA:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ordem concluída não pode ser alterada",
            )

        novo = dados.status
        anterior = ordem.status

        # Regra 4: ao colocar EM ANDAMENTO, checa o limite do técnico.
        if novo == StatusOrdem.EM_ANDAMENTO:
            if not ordem.tecnico_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Atribua um técnico antes de iniciar a ordem",
                )
            em_andamento = self.repo.contar_em_andamento_do_tecnico(ordem.tecnico_id)
            # se a própria ordem já não estava em andamento, ela entraria como +1
            if anterior != StatusOrdem.EM_ANDAMENTO and em_andamento >= MAX_ORDENS_EM_ANDAMENTO:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=(
                        f"O técnico já possui {MAX_ORDENS_EM_ANDAMENTO} ordens em "
                        "andamento (limite máximo)"
                    ),
                )

        # Regra 1: não conclui sem técnico responsável.
        if novo == StatusOrdem.CONCLUIDA:
            if not ordem.tecnico_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Não é possível concluir uma ordem sem técnico responsável",
                )
            # Regra 6: marca a data de conclusão (usada no cálculo de tempo).
            ordem.data_conclusao = datetime.now(timezone.utc)

        # Regra 7: cancelamento exige motivo.
        if novo == StatusOrdem.CANCELADA:
            if not dados.motivo_cancelamento:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="É obrigatório informar o motivo do cancelamento",
                )
            ordem.motivo_cancelamento = dados.motivo_cancelamento

        ordem.status = novo
        ordem = self.repo.salvar(ordem)

        # Regra 3: registra a mudança no histórico.
        self._registrar_historico(ordem, anterior, novo, dados.observacao)
        return ordem

    # ---------- peças na ordem ----------
    def adicionar_peca(self, ordem_id: int, dados: AdicionarPeca) -> OrdemServico:
        ordem = self.buscar(ordem_id)
        self._garantir_editavel(ordem)

        # Regra 8: consumir do estoque (bloqueia se faltar) — delega ao PecaService.
        self.peca_service.consumir_para_ordem(dados.peca_id, dados.quantidade)

        self.repo.adicionar_peca(
            OrdemPeca(
                ordem_id=ordem.id,
                peca_id=dados.peca_id,
                quantidade=dados.quantidade,
            )
        )
        return self.buscar(ordem_id)

    # ---------- cálculo de tempo (regra 6) ----------
    def calcular_tempo_horas(self, ordem: OrdemServico) -> float | None:
        """Tempo entre abertura e conclusão, em horas. None se ainda aberta."""
        if not ordem.data_conclusao:
            return None
        abertura = ordem.data_abertura
        conclusao = ordem.data_conclusao
        # garante que ambas tenham fuso para a subtração não quebrar
        if abertura.tzinfo is None:
            abertura = abertura.replace(tzinfo=timezone.utc)
        if conclusao.tzinfo is None:
            conclusao = conclusao.replace(tzinfo=timezone.utc)
        segundos = (conclusao - abertura).total_seconds()
        return round(segundos / 3600, 2)

    # ---------- helpers privados ----------
    def _garantir_editavel(self, ordem: OrdemServico):
        if ordem.status == StatusOrdem.CONCLUIDA:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ordem concluída não pode ser editada",
            )
        if ordem.status == StatusOrdem.CANCELADA:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ordem cancelada não pode ser editada",
            )

    def _registrar_historico(self, ordem, anterior, novo, observacao):
        self.repo.registrar_historico(
            HistoricoStatus(
                ordem_id=ordem.id,
                status_anterior=anterior,
                status_novo=novo,
                observacao=observacao,
            )
        )
