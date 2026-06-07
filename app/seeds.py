"""
Script de seeds: popula o banco com dados iniciais para teste/demonstração.

Cria:
- 1 admin, 2 técnicos e 1 atendente
- 3 clientes
- 4 peças com estoque
- 2 ordens de serviço de exemplo

Rodar com:  python -m app.seeds
"""
from app.core.database import SessionLocal
from app.core.security import hash_senha
from app.shared.enums import (
    PerfilUsuario, StatusOrdem, PrioridadeOrdem, TipoMovimentacaoEstoque
)
from app.modules.auth.model import Usuario
from app.modules.clientes.model import Cliente
from app.modules.pecas.model import Peca, MovimentacaoEstoque
from app.modules.ordens.model import OrdemServico, HistoricoStatus


def rodar_seeds():
    db = SessionLocal()
    try:
        if db.query(Usuario).count() > 0:
            print("Banco já possui dados. Seeds não foram aplicados novamente.")
            return

        # --- Usuários ---
        admin = Usuario(
            nome="Administrador", email="admin@assistencia.com",
            senha_hash=hash_senha("admin123"), perfil=PerfilUsuario.ADMIN,
        )
        tecnico1 = Usuario(
            nome="Carlos Técnico", email="carlos@assistencia.com",
            senha_hash=hash_senha("tecnico123"), perfil=PerfilUsuario.TECNICO,
        )
        tecnico2 = Usuario(
            nome="Ana Técnica", email="ana@assistencia.com",
            senha_hash=hash_senha("tecnico123"), perfil=PerfilUsuario.TECNICO,
        )
        atendente = Usuario(
            nome="Júlia Atendente", email="julia@assistencia.com",
            senha_hash=hash_senha("atende123"), perfil=PerfilUsuario.ATENDENTE,
        )
        db.add_all([admin, tecnico1, tecnico2, atendente])
        db.commit()

        # --- Clientes ---
        clientes = [
            Cliente(nome="João Silva", cpf="12345678901",
                    telefone="62999990001", email="joao@email.com",
                    cidade="Anápolis", estado="GO"),
            Cliente(nome="Maria Souza", cpf="98765432100",
                    telefone="62999990002", email="maria@email.com",
                    cidade="Goiânia", estado="GO"),
            Cliente(nome="Pedro Santos", cpf="11122233344",
                    telefone="62999990003", email="pedro@email.com",
                    cidade="Brasília", estado="DF"),
        ]
        db.add_all(clientes)
        db.commit()

        # --- Peças ---
        pecas = [
            Peca(nome="Tela LCD 15\"", codigo="TELA-LCD-15", preco=350.0, estoque=10),
            Peca(nome="Bateria Notebook", codigo="BAT-NB-01", preco=180.0, estoque=15),
            Peca(nome="Teclado USB", codigo="TEC-USB-01", preco=80.0, estoque=20),
            Peca(nome="Fonte 90W", codigo="FONTE-90W", preco=120.0, estoque=8),
        ]
        db.add_all(pecas)
        db.commit()
        # Movimentação de estoque inicial para cada peça
        for p in pecas:
            db.add(MovimentacaoEstoque(
                peca_id=p.id, tipo=TipoMovimentacaoEstoque.ENTRADA,
                quantidade=p.estoque, estoque_resultante=p.estoque,
                observacao="Estoque inicial (seed)",
            ))
        db.commit()

        # --- Ordens de serviço ---
        os1 = OrdemServico(
            numero="OS-00001", cliente_id=clientes[0].id, tecnico_id=tecnico1.id,
            equipamento="Notebook Dell Inspiron",
            descricao_problema="Tela não liga",
            status=StatusOrdem.EM_ANDAMENTO, prioridade=PrioridadeOrdem.ALTA,
        )
        os2 = OrdemServico(
            numero="OS-00002", cliente_id=clientes[1].id,
            equipamento="Impressora HP",
            descricao_problema="Não puxa papel",
            status=StatusOrdem.ABERTA, prioridade=PrioridadeOrdem.MEDIA,
        )
        db.add_all([os1, os2])
        db.commit()

        db.add_all([
            HistoricoStatus(ordem_id=os1.id, status_anterior=None,
                            status_novo=StatusOrdem.ABERTA, observacao="Ordem aberta"),
            HistoricoStatus(ordem_id=os1.id, status_anterior=StatusOrdem.ABERTA,
                            status_novo=StatusOrdem.EM_ANDAMENTO,
                            observacao="Técnico iniciou o reparo"),
            HistoricoStatus(ordem_id=os2.id, status_anterior=None,
                            status_novo=StatusOrdem.ABERTA, observacao="Ordem aberta"),
        ])
        db.commit()

        print("Seeds aplicados com sucesso!")
        print("Login admin:    admin@assistencia.com / admin123")
        print("Login técnico:  carlos@assistencia.com / tecnico123")
        print("Login atendente: julia@assistencia.com / atende123")
    finally:
        db.close()


if __name__ == "__main__":
    rodar_seeds()
