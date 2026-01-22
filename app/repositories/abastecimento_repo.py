from datetime import date

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.abastecimento import Abastecimento, TipoCombustivel
from app.schemas.abastecimento import AbastecimentoCreate, AbastecimentoUpdate


class AbastecimentoRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, abastecimento: AbastecimentoCreate) -> Abastecimento:
        db_abastecimento = Abastecimento(**abastecimento.model_dump())
        self.db.add(db_abastecimento)
        await self.db.commit()
        await self.db.refresh(db_abastecimento)
        return db_abastecimento

    async def create_with_dict(self, abastecimento_dict: dict) -> Abastecimento:
        """Cria abastecimento com flag de anomalia"""
        db_abastecimento = Abastecimento(**abastecimento_dict)
        self.db.add(db_abastecimento)
        await self.db.commit()
        await self.db.refresh(db_abastecimento)
        return db_abastecimento

    async def get_by_id(self, abastecimento_id: int) -> Abastecimento | None:
        result = await self.db.execute(
            select(Abastecimento).where(Abastecimento.id == abastecimento_id)
        )
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Abastecimento]:
        result = await self.db.execute(select(Abastecimento).offset(skip).limit(limit))
        return result.scalars().all()

    async def get_all_with_filters(
        self,
        skip: int = 0,
        limit: int = 100,
        tipo_combustivel: TipoCombustivel | None = None,
        data_inicio: date | None = None,
        data_fim: date | None = None,
    ) -> list[Abastecimento]:
        """Lista abastecimentos com filtros opcionais"""
        query = select(Abastecimento)

        if tipo_combustivel:
            query = query.where(Abastecimento.tipo_combustivel == tipo_combustivel)

        if data_inicio:
            query = query.where(func.date(Abastecimento.data_hora) >= data_inicio)

        if data_fim:
            query = query.where(func.date(Abastecimento.data_hora) <= data_fim)

        result = await self.db.execute(query.offset(skip).limit(limit))
        return result.scalars().all()

    async def get_by_cpf(
        self, cpf: str, skip: int = 0, limit: int = 100
    ) -> list[Abastecimento]:
        result = await self.db.execute(
            select(Abastecimento)
            .where(Abastecimento.cpf_motorista == cpf)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def update(
        self, abastecimento_id: int, abastecimento_update: AbastecimentoUpdate
    ) -> Abastecimento | None:
        db_abastecimento = await self.get_by_id(abastecimento_id)
        if db_abastecimento:
            update_data = abastecimento_update.model_dump(exclude_unset=True)
            for key, value in update_data.items():
                setattr(db_abastecimento, key, value)
            await self.db.commit()
            await self.db.refresh(db_abastecimento)
            return db_abastecimento
        return None

    async def delete(self, abastecimento_id: int) -> bool:
        db_abastecimento = await self.get_by_id(abastecimento_id)
        if db_abastecimento:
            await self.db.delete(db_abastecimento)
            await self.db.commit()
            return True
        return False
