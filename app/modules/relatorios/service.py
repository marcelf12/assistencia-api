"""
Service do módulo relatorios: as consultas agregadas exigidas pelo enunciado.

1. Quantidade de ordens por status
2. Ordens em atraso
3. Técnicos com mais atendimentos
4. Peças mais utilizadas
5. Tempo médio de atendimento
"""
from datetime import datetime, timezone

from app.modules.ordens.repository import OrdemRepository
from app.modules.auth.repository import UsuarioRepository
from app.modules.pecas.repository import PecaRepository
from app.modules.ordens.service import OrdemService


class RelatorioService:
    def __init__(
        self,
        ordem_repo: OrdemRepository,
        usuario_repo: UsuarioRepository,
        peca_repo: PecaRepository,
        ordem_service: OrdemService,
    ):
        self.ordem_repo = ordem_repo
        self.usuario_repo = usuario_repo
        self.peca_repo = peca_repo
        self.ordem_service = ordem_service

    def ordens_por_status(self) -> dict:
        resultado = self.ordem_repo.contar_por_status()
        return {status.value: total for status, total in resultado}

    def ordens_em_atraso(self) -> list[dict]:
        agora = datetime.now(timezone.utc)
        ordens = self.ordem_repo.ordens_em_atraso(agora)
        return [
            {
                "id": o.id,
                "numero": o.numero,
                "status": o.status.value,
                "prazo": o.prazo,
                "prioridade": o.prioridade.value,
            }
            for o in ordens
        ]

    def tecnicos_com_mais_atendimentos(self) -> list[dict]:
        resultado = self.ordem_repo.tecnicos_com_mais_atendimentos()
        saida = []
        for tecnico_id, total in resultado:
            tecnico = self.usuario_repo.buscar_por_id(tecnico_id)
            saida.append(
                {
                    "tecnico_id": tecnico_id,
                    "nome": tecnico.nome if tecnico else "desconhecido",
                    "total_atendimentos": total,
                }
            )
        return saida

    def pecas_mais_utilizadas(self) -> list[dict]:
        resultado = self.ordem_repo.pecas_mais_utilizadas()
        saida = []
        for peca_id, total in resultado:
            peca = self.peca_repo.buscar_por_id(peca_id)
            saida.append(
                {
                    "peca_id": peca_id,
                    "nome": peca.nome if peca else "desconhecida",
                    "quantidade_utilizada": int(total),
                }
            )
        return saida

    def tempo_medio_atendimento(self) -> dict:
        ordens = self.ordem_repo.ordens_concluidas_com_datas()
        tempos = [
            self.ordem_service.calcular_tempo_horas(o)
            for o in ordens
        ]
        tempos = [t for t in tempos if t is not None]
        if not tempos:
            return {"tempo_medio_horas": None, "ordens_concluidas": 0}
        return {
            "tempo_medio_horas": round(sum(tempos) / len(tempos), 2),
            "ordens_concluidas": len(tempos),
        }
