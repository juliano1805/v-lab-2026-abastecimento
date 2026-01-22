import enum

from sqlalchemy import Boolean, Column, DateTime, Enum, Float, Integer, String

from app.core.database import Base


class TipoCombustivel(enum.Enum):
    GASOLINA = "GASOLINA"
    ETANOL = "ETANOL"
    DIESEL = "DIESEL"


class Abastecimento(Base):
    __tablename__ = "abastecimentos"

    id = Column(Integer, primary_key=True, index=True)
    id_posto = Column(Integer, nullable=False, index=True)
    data_hora = Column(DateTime, nullable=False)
    tipo_combustivel = Column(Enum(TipoCombustivel), nullable=False)
    preco_por_litro = Column(Float, nullable=False)
    volume_abastecido = Column(Float, nullable=False)
    cpf_motorista = Column(String(11), nullable=False, index=True)
    improper_data = Column(Boolean, default=False, nullable=False)  # Flag de anomalia

    def __repr__(self):
        return f"<Abastecimento(id={self.id}, posto={self.id_posto}, cpf={self.cpf_motorista})>"
