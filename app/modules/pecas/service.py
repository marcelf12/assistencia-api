"""
Service do módulo pecas: regras de negócio de estoque.

Regras implementadas:
- O estoque nunca pode ficar negativo.
- Toda movimentação (entrada/saída) gera um registro no histórico.
- Peça sem estoque bloqueia a utilização (validado aqui e no módulo de ordens).
"""
from fastapi import HTTPException, status

from app.modules.pecas.model import Peca, MovimentacaoEstoque
from app.modules.pecas.repository import PecaRepository
from app.modules.pecas.schema import PecaCriar, PecaAtualizar, MovimentarEstoque
from app.shared.enums import TipoMovimentacaoEstoque


class PecaService:
    def __init__(self, repo: PecaRepository):
        self.repo = repo

    def criar(self, dados: PecaCriar) -> Peca:
        if self.repo.buscar_por_codigo(dados.codigo):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Já existe uma peça com este código",
            )
        peca = Peca(
            nome=dados.nome,
            codigo=dados.codigo,
            descricao=dados.descricao,
            preco=dados.preco,
            estoque=dados.estoque,
        )
        peca = self.repo.criar(peca)

        # Estoque inicial também gera histórico, se houver.
        if dados.estoque > 0:
            self.repo.registrar_movimentacao(
                MovimentacaoEstoque(
                    peca_id=peca.id,
                    tipo=TipoMovimentacaoEstoque.ENTRADA,
                    quantidade=dados.estoque,
                    estoque_resultante=peca.estoque,
                    observacao="Estoque inicial",
                )
            )
        return peca

    def buscar(self, peca_id: int) -> Peca:
        peca = self.repo.buscar_por_id(peca_id)
        if not peca:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Peça não encontrada"
            )
        return peca

    def listar(self) -> list[Peca]:
        return self.repo.listar()

    def atualizar(self, peca_id: int, dados: PecaAtualizar) -> Peca:
        peca = self.buscar(peca_id)
        for campo in ("nome", "descricao", "preco"):
            valor = getattr(dados, campo)
            if valor is not None:
                setattr(peca, campo, valor)
        return self.repo.salvar(peca)

    def movimentar(self, peca_id: int, dados: MovimentarEstoque) -> Peca:
        """Aplica uma entrada ou saída de estoque, com as devidas regras."""
        peca = self.buscar(peca_id)

        if dados.tipo == TipoMovimentacaoEstoque.ENTRADA:
            peca.estoque += dados.quantidade
        else:  # SAÍDA
            # Regra: estoque não pode ficar negativo.
            if dados.quantidade > peca.estoque:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=(
                        f"Estoque insuficiente. Disponível: {peca.estoque}, "
                        f"solicitado: {dados.quantidade}"
                    ),
                )
            peca.estoque -= dados.quantidade

        peca = self.repo.salvar(peca)

        # Regra: toda movimentação gera histórico.
        self.repo.registrar_movimentacao(
            MovimentacaoEstoque(
                peca_id=peca.id,
                tipo=dados.tipo,
                quantidade=dados.quantidade,
                estoque_resultante=peca.estoque,
                observacao=dados.observacao,
            )
        )
        return peca

    def consumir_para_ordem(self, peca_id: int, quantidade: int) -> Peca:
        """
        Usado pelo módulo de ordens ao vincular peça a uma OS.
        Regra: peça sem estoque (ou insuficiente) bloqueia a utilização.
        """
        peca = self.buscar(peca_id)
        if peca.estoque <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Peça '{peca.nome}' sem estoque",
            )
        if quantidade > peca.estoque:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    f"Estoque insuficiente para '{peca.nome}'. "
                    f"Disponível: {peca.estoque}, solicitado: {quantidade}"
                ),
            )
        peca.estoque -= quantidade
        peca = self.repo.salvar(peca)
        self.repo.registrar_movimentacao(
            MovimentacaoEstoque(
                peca_id=peca.id,
                tipo=TipoMovimentacaoEstoque.SAIDA,
                quantidade=quantidade,
                estoque_resultante=peca.estoque,
                observacao="Utilizada em ordem de serviço",
            )
        )
        return peca
