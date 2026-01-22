from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, field_validator

from app.utils.cpf import validar_cpf


class TipoCombustivel(str, Enum):
    GASOLINA = "GASOLINA"
    ETANOL = "ETANOL"
    DIESEL = "DIESEL"


class AbastecimentoBase(BaseModel):
    id_posto: int
    data_hora: datetime
    tipo_combustivel: TipoCombustivel
    preco_por_litro: float
    volume_abastecido: float
    cpf_motorista: str

    @field_validator("cpf_motorista")
    @classmethod
    def validate_cpf(cls, v: str) -> str:
        cpf_limpo = "".join(filter(str.isdigit, v))
        if not validar_cpf(cpf_limpo):
            raise ValueError("CPF inválido")
        return cpf_limpo

    @field_validator("preco_por_litro", "volume_abastecido")
    @classmethod
    def validate_positive_numbers(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("Valor deve ser maior que zero")
        return v

    @field_validator("id_posto")
    @classmethod
    def validate_id_posto(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("ID do posto deve ser maior que zero")
        return v


class AbastecimentoCreate(AbastecimentoBase):
    pass


class AbastecimentoUpdate(BaseModel):
    id_posto: int | None = None
    data_hora: datetime | None = None
    tipo_combustivel: TipoCombustivel | None = None
    preco_por_litro: float | None = None
    volume_abastecido: float | None = None
    cpf_motorista: str | None = None

    @field_validator("cpf_motorista")
    @classmethod
    def validate_cpf(cls, v: str | None) -> str | None:
        if v:
            cpf_limpo = "".join(filter(str.isdigit, v))
            if not validar_cpf(cpf_limpo):
                raise ValueError("CPF inválido")
            return cpf_limpo
        return v

    @field_validator("preco_por_litro", "volume_abastecido")
    @classmethod
    def validate_positive_numbers(cls, v: float | None) -> float | None:
        if v is not None and v <= 0:
            raise ValueError("Valor deve ser maior que zero")
        return v


class AbastecimentoResponse(AbastecimentoBase):
    id: int
    improper_data: bool = False

    model_config = ConfigDict(from_attributes=True)
