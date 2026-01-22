from datetime import date as date_type

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.abastecimento import Abastecimento, TipoCombustivel
from app.repositories.abastecimento_repo import AbastecimentoRepository
from app.schemas.abastecimento import (
    AbastecimentoCreate,
    AbastecimentoResponse,
    AbastecimentoUpdate,
)


class AbastecimentoService:
    def __init__(self, db: AsyncSession):
        self.repository = AbastecimentoRepository(db)
        self.db = db

    async def _verificar_anomalia_preco(
        self, tipo_combustivel: TipoCombustivel, preco: float
    ) -> bool:
        """Verifica se o preço está 25% acima da média histórica"""
        result = await self.db.execute(
            select(func.avg(Abastecimento.preco_por_litro)).where(
                Abastecimento.tipo_combustivel == tipo_combustivel
            )
        )
        media_historica = result.scalar()

        if not media_historica:
            medias_mockadas = {
                TipoCombustivel.GASOLINA: 6.50,
                TipoCombustivel.ETANOL: 4.20,
                TipoCombustivel.DIESEL: 5.80,
            }
            media_historica = medias_mockadas.get(tipo_combustivel, 6.00)

        limite_anomalia = media_historica * 1.25
        return preco > limite_anomalia

    async def create_abastecimento(
        self, abastecimento: AbastecimentoCreate
    ) -> AbastecimentoResponse:
        """Cria um novo abastecimento com verificação de anomalia"""
        try:
            anomalia = await self._verificar_anomalia_preco(
                abastecimento.tipo_combustivel, abastecimento.preco_por_litro
            )

            abastecimento_dict = abastecimento.model_dump()
            abastecimento_dict["improper_data"] = anomalia

            db_abastecimento = await self.repository.create_with_dict(
                abastecimento_dict
            )
            return AbastecimentoResponse.model_validate(db_abastecimento)
        except Exception as e:
            raise HTTPException(
                status_code=400, detail=f"Erro ao criar abastecimento: {str(e)}"
            ) from e

    async def get_abastecimento(self, abastecimento_id: int) -> AbastecimentoResponse:
        """Busca um abastecimento por ID"""
        db_abastecimento = await self.repository.get_by_id(abastecimento_id)
        if not db_abastecimento:
            raise HTTPException(status_code=404, detail="Abastecimento não encontrado")
        return AbastecimentoResponse.model_validate(db_abastecimento)

    async def get_all_abastecimentos(
        self,
        skip: int = 0,
        limit: int = 100,
        tipo_combustivel: TipoCombustivel | None = None,
        data_inicio: date_type | None = None,
        data_fim: date_type | None = None,
    ) -> list[AbastecimentoResponse]:
        """Lista todos os abastecimentos com filtros opcionais"""
        db_abastecimentos = await self.repository.get_all_with_filters(
            skip=skip,
            limit=limit,
            tipo_combustivel=tipo_combustivel,
            data_inicio=data_inicio,
            data_fim=data_fim,
        )
        return [AbastecimentoResponse.model_validate(ab) for ab in db_abastecimentos]

    async def get_abastecimentos_by_cpf(
        self, cpf: str, skip: int = 0, limit: int = 100
    ) -> list[AbastecimentoResponse]:
        """Lista abastecimentos por CPF"""
        db_abastecimentos = await self.repository.get_by_cpf(
            cpf, skip=skip, limit=limit
        )
        return [AbastecimentoResponse.model_validate(ab) for ab in db_abastecimentos]

    async def update_abastecimento(
        self, abastecimento_id: int, abastecimento_update: AbastecimentoUpdate
    ) -> AbastecimentoResponse:
        """Atualiza um abastecimento"""
        db_abastecimento = await self.repository.update(
            abastecimento_id, abastecimento_update
        )
        if not db_abastecimento:
            raise HTTPException(status_code=404, detail="Abastecimento não encontrado")
        return AbastecimentoResponse.model_validate(db_abastecimento)

    async def delete_abastecimento(self, abastecimento_id: int) -> dict:
        """Deleta um abastecimento"""
        success = await self.repository.delete(abastecimento_id)
        if not success:
            raise HTTPException(status_code=404, detail="Abastecimento não encontrado")
        return {"message": "Abastecimento deletado com sucesso"}

    async def calculate_statistics_by_cpf(self, cpf: str) -> dict:
        """Calcula estatísticas de abastecimento por CPF"""
        abastecimentos = await self.repository.get_by_cpf(cpf, skip=0, limit=1000)

        if not abastecimentos:
            raise HTTPException(
                status_code=404, detail="Nenhum abastecimento encontrado para este CPF"
            )

        total_litros = sum(ab.volume_abastecido for ab in abastecimentos)
        total_valor = sum(
            ab.volume_abastecido * ab.preco_por_litro for ab in abastecimentos
        )
        total_abastecimentos = len(abastecimentos)

        media_litros = total_litros / total_abastecimentos
        media_valor = total_valor / total_abastecimentos

        return {
            "cpf": cpf,
            "total_abastecimentos": total_abastecimentos,
            "total_litros": round(total_litros, 2),
            "total_valor": round(total_valor, 2),
            "media_litros_por_abastecimento": round(media_litros, 2),
            "media_valor_por_abastecimento": round(media_valor, 2),
        }
