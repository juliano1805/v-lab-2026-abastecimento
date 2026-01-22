from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import verify_api_key
from app.core.database import get_db
from app.models.abastecimento import TipoCombustivel
from app.schemas.abastecimento import (
    AbastecimentoCreate,
    AbastecimentoResponse,
    AbastecimentoUpdate,
)
from app.services.abastecimento_service import AbastecimentoService

router = APIRouter()


def get_abastecimento_service(
    db: AsyncSession = Depends(get_db),
) -> AbastecimentoService:
    return AbastecimentoService(db)


@router.post("/abastecimentos/", response_model=AbastecimentoResponse)
async def create_abastecimento(
    abastecimento: AbastecimentoCreate,
    service: AbastecimentoService = Depends(get_abastecimento_service),
    _: str = Depends(verify_api_key),
):
    """
    Cria um novo registro de abastecimento

    **Autenticação necessária**: Forneça a API Key no header 'X-API-Key'
    """
    return await service.create_abastecimento(abastecimento)


@router.get("/abastecimentos/", response_model=list[AbastecimentoResponse])
async def list_abastecimentos(
    page: int = Query(1, ge=1, description="Número da página"),
    size: int = Query(50, ge=1, le=1000, description="Tamanho da página"),
    tipo_combustivel: TipoCombustivel | None = Query(
        None, description="Filtrar por tipo de combustível"
    ),
    data_inicio: date | None = Query(None, description="Data inicial (YYYY-MM-DD)"),
    data_fim: date | None = Query(None, description="Data final (YYYY-MM-DD)"),
    service: AbastecimentoService = Depends(get_abastecimento_service),
):
    """Lista todos os abastecimentos com paginação e filtros"""
    skip = (page - 1) * size
    return await service.get_all_abastecimentos(
        skip=skip,
        limit=size,
        tipo_combustivel=tipo_combustivel,
        data_inicio=data_inicio,
        data_fim=data_fim,
    )


@router.get("/abastecimentos/{abastecimento_id}", response_model=AbastecimentoResponse)
async def get_abastecimento(
    abastecimento_id: int,
    service: AbastecimentoService = Depends(get_abastecimento_service),
):
    """Busca um abastecimento específico por ID"""
    return await service.get_abastecimento(abastecimento_id)


@router.put("/abastecimentos/{abastecimento_id}", response_model=AbastecimentoResponse)
async def update_abastecimento(
    abastecimento_id: int,
    abastecimento_update: AbastecimentoUpdate,
    service: AbastecimentoService = Depends(get_abastecimento_service),
):
    """Atualiza um registro de abastecimento"""
    return await service.update_abastecimento(abastecimento_id, abastecimento_update)


@router.delete("/abastecimentos/{abastecimento_id}")
async def delete_abastecimento(
    abastecimento_id: int,
    service: AbastecimentoService = Depends(get_abastecimento_service),
):
    """Deleta um registro de abastecimento"""
    return await service.delete_abastecimento(abastecimento_id)


@router.get("/motoristas/{cpf}/historico", response_model=list[AbastecimentoResponse])
async def get_motorista_historico(
    cpf: str,
    page: int = Query(1, ge=1, description="Número da página"),
    size: int = Query(50, ge=1, le=1000, description="Tamanho da página"),
    service: AbastecimentoService = Depends(get_abastecimento_service),
):
    """Retorna todos os abastecimentos de um motorista específico"""
    skip = (page - 1) * size
    return await service.get_abastecimentos_by_cpf(cpf, skip=skip, limit=size)


@router.get("/abastecimentos/estatisticas/{cpf}")
async def get_statistics_by_cpf(
    cpf: str, service: AbastecimentoService = Depends(get_abastecimento_service)
):
    """Obtém estatísticas de abastecimento por CPF"""
    return await service.calculate_statistics_by_cpf(cpf)
