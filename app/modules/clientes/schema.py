"""Schemas (validação) do módulo de Clientes."""
import re
from pydantic import BaseModel, EmailStr, ConfigDict, field_validator


def _so_digitos(valor: str) -> str:
    """Remove tudo que não for número (pontos, traços, etc.)."""
    return re.sub(r"\D", "", valor or "")


class ClienteBase(BaseModel):
    nome: str
    cpf: str
    telefone: str
    email: EmailStr

    @field_validator("cpf")
    @classmethod
    def validar_cpf(cls, v: str) -> str:
        digitos = _so_digitos(v)
        if len(digitos) != 11:
            raise ValueError("CPF deve conter 11 dígitos")
        return digitos


class ClienteCriar(ClienteBase):
    """Para cadastrar. O CEP é opcional; se vier, o endereço é buscado no ViaCEP."""
    cep: str | None = None
    numero: str | None = None
    complemento: str | None = None


class ClienteAtualizar(BaseModel):
    """Para editar. Todos os campos são opcionais (atualiza só o que vier)."""
    nome: str | None = None
    telefone: str | None = None
    email: EmailStr | None = None
    cep: str | None = None
    numero: str | None = None
    complemento: str | None = None


class ClienteResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    cpf: str
    telefone: str
    email: EmailStr
    cep: str | None = None
    logradouro: str | None = None
    bairro: str | None = None
    cidade: str | None = None
    estado: str | None = None
    numero: str | None = None
    complemento: str | None = None
