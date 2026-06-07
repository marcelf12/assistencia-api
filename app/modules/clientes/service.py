"""Service do módulo clientes: regras de cadastro, edição e busca."""
from fastapi import HTTPException, status

from app.modules.clientes.model import Cliente
from app.modules.clientes.repository import ClienteRepository
from app.modules.clientes.schema import ClienteCriar, ClienteAtualizar
from app.shared.viacep import buscar_endereco_por_cep, ViaCEPError


class ClienteService:
    def __init__(self, repo: ClienteRepository):
        self.repo = repo

    def criar(self, dados: ClienteCriar) -> Cliente:
        # Regra: CPF é único no sistema.
        if self.repo.buscar_por_cpf(dados.cpf):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Já existe um cliente com este CPF",
            )

        cliente = Cliente(
            nome=dados.nome,
            cpf=dados.cpf,
            telefone=dados.telefone,
            email=dados.email,
            numero=dados.numero,
            complemento=dados.complemento,
        )

        # Integração externa: se veio CEP, busca o endereço no ViaCEP.
        # Se a consulta falhar, NÃO quebramos o cadastro — salvamos sem o
        # endereço completo (tratamento de erro de integração).
        if dados.cep:
            try:
                endereco = buscar_endereco_por_cep(dados.cep)
                cliente.cep = endereco["cep"]
                cliente.logradouro = endereco["logradouro"]
                cliente.bairro = endereco["bairro"]
                cliente.cidade = endereco["cidade"]
                cliente.estado = endereco["estado"]
            except ViaCEPError:
                cliente.cep = dados.cep  # guarda o CEP cru, sem o resto

        return self.repo.criar(cliente)

    def buscar(self, cliente_id: int) -> Cliente:
        cliente = self.repo.buscar_por_id(cliente_id)
        if not cliente:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Cliente não encontrado",
            )
        return cliente

    def listar(self, termo: str | None = None) -> list[Cliente]:
        return self.repo.listar(termo)

    def atualizar(self, cliente_id: int, dados: ClienteAtualizar) -> Cliente:
        cliente = self.buscar(cliente_id)

        # Atualiza apenas os campos que vieram preenchidos.
        for campo in ("nome", "telefone", "email", "numero", "complemento"):
            valor = getattr(dados, campo)
            if valor is not None:
                setattr(cliente, campo, valor)

        # Se mudou o CEP, refaz a busca de endereço.
        if dados.cep:
            try:
                endereco = buscar_endereco_por_cep(dados.cep)
                cliente.cep = endereco["cep"]
                cliente.logradouro = endereco["logradouro"]
                cliente.bairro = endereco["bairro"]
                cliente.cidade = endereco["cidade"]
                cliente.estado = endereco["estado"]
            except ViaCEPError:
                cliente.cep = dados.cep

        return self.repo.atualizar(cliente)
