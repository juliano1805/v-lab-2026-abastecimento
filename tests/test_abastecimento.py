"""
Testes unitários para o sistema de abastecimento
"""

import asyncio
import os

from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

# Set testing flag before importing app
os.environ["TESTING"] = "true"

from app.core.database import Base, get_db
from app.main import app

# Banco de teste
SQLALCHEMY_DATABASE_URL = "sqlite+aiosqlite:///./test.db"
engine = create_async_engine(SQLALCHEMY_DATABASE_URL, future=True)
TestingSessionLocal = async_sessionmaker(
    autocommit=False, autoflush=False, bind=engine, expire_on_commit=False
)


async def init_models():
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)
        await connection.run_sync(Base.metadata.create_all)


asyncio.run(init_models())


async def override_get_db():
    async with TestingSessionLocal() as db:
        yield db


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


class TestCPFValidation:
    """Testes para validação de CPF"""

    def test_cpf_valido_invalido(self):
        """Testa se a validação de CPF aceita CPFs válidos e rejeita inválidos"""

        headers = {"X-API-Key": "vlab-api-key-2026-secure"}

        payload_valido = {
            "id_posto": 1,
            "data_hora": "2026-01-21T10:30:00",
            "tipo_combustivel": "GASOLINA",
            "preco_por_litro": 6.50,
            "volume_abastecido": 30.0,
            "cpf_motorista": "12345678909",  # CPF válido
        }

        response = client.post(
            "/api/v1/abastecimentos/", json=payload_valido, headers=headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data["cpf_motorista"] == "12345678909"

        payload_invalido = {
            "id_posto": 1,
            "data_hora": "2026-01-21T10:30:00",
            "tipo_combustivel": "GASOLINA",
            "preco_por_litro": 6.50,
            "volume_abastecido": 30.0,
            "cpf_motorista": "123",  # CPF inválido - muito curto
        }

        response = client.post(
            "/api/v1/abastecimentos/", json=payload_invalido, headers=headers
        )
        assert response.status_code == 422  # Erro de validação

        payload_invalido2 = {
            "id_posto": 1,
            "data_hora": "2026-01-21T10:30:00",
            "tipo_combustivel": "GASOLINA",
            "preco_por_litro": 6.50,
            "volume_abastecido": 30.0,
            "cpf_motorista": "123.456.789-10",  # CPF com formatação
        }

        response = client.post(
            "/api/v1/abastecimentos/", json=payload_invalido2, headers=headers
        )
        assert response.status_code == 422  # Erro de validação


class TestAnomaliaDetection:
    """Testes para detecção de anomalia de preço"""

    def test_anomalia_25_porcento(self):
        """Testa se a detecção de anomalia marca corretamente preços 25% superiores"""

        headers = {"X-API-Key": "vlab-api-key-2026-secure"}

        # Base para média
        abastecimentos_normais = [
            {
                "id_posto": 1,
                "data_hora": "2026-01-20T10:00:00",
                "tipo_combustivel": "GASOLINA",
                "preco_por_litro": 6.00,
                "volume_abastecido": 30.0,
                "cpf_motorista": "63422852840",  # CPF válido
            },
            {
                "id_posto": 2,
                "data_hora": "2026-01-20T11:00:00",
                "tipo_combustivel": "GASOLINA",
                "preco_por_litro": 6.50,
                "volume_abastecido": 25.0,
                "cpf_motorista": "35646075955",  # CPF válido
            },
            {
                "id_posto": 3,
                "data_hora": "2026-01-20T12:00:00",
                "tipo_combustivel": "GASOLINA",
                "preco_por_litro": 7.00,
                "volume_abastecido": 35.0,
                "cpf_motorista": "99279147927",  # CPF válido
            },
        ]

        for payload in abastecimentos_normais:
            response = client.post(
                "/api/v1/abastecimentos/", json=payload, headers=headers
            )
            assert response.status_code == 200
            data = response.json()
            assert not data["improper_data"]  # Preços normais

        # Preço normal
        payload_normal = {
            "id_posto": 4,
            "data_hora": "2026-01-21T14:00:00",
            "tipo_combustivel": "GASOLINA",
            "preco_por_litro": 7.50,  # Preço dentro da normalidade
            "volume_abastecido": 40.0,
            "cpf_motorista": "32670707599",  # CPF válido
        }

        response = client.post(
            "/api/v1/abastecimentos/", json=payload_normal, headers=headers
        )
        assert response.status_code == 200
        data = response.json()
        assert not data["improper_data"]  # Não deve marcar como anomalia

        # Preço anômalo
        payload_anomalo = {
            "id_posto": 5,
            "data_hora": "2026-01-21T15:00:00",
            "tipo_combustivel": "GASOLINA",
            "preco_por_litro": 12.00,  # Preço muito alto (> 25% da média)
            "volume_abastecido": 30.0,
            "cpf_motorista": "31448631149",  # CPF válido
        }

        response = client.post(
            "/api/v1/abastecimentos/", json=payload_anomalo, headers=headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data["improper_data"]  # DEVE marcar como anomalia
        assert data["preco_por_litro"] == 12.00

        # Etanol anômalo
        payload_etanol_anomalo = {
            "id_posto": 6,
            "data_hora": "2026-01-21T16:00:00",
            "tipo_combustivel": "ETANOL",
            "preco_por_litro": 8.00,  # Muito alto para etanol (média ~4.20)
            "volume_abastecido": 25.0,
            "cpf_motorista": "33935520662",  # CPF válido
        }

        response = client.post(
            "/api/v1/abastecimentos/", json=payload_etanol_anomalo, headers=headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data["improper_data"]  # DEVE marcar como anomalia
