#!/usr/bin/env python3
"""
Teste das melhorias implementadas
"""
import requests

# 1. Testar paginação
print("🧪 TESTANDO MELHORIAS")
print("=" * 40)

print("\n📊 1. TESTANDO PAGINAÇÃO:")
response = requests.get('http://localhost:8000/api/v1/abastecimentos/?page=1&size=5')
print(f"Status: {response.status_code}")
if response.status_code == 200:
    data = response.json()
    print(f"Registros retornados: {len(data)}")
    for item in data[:3]:
        print(f"  - ID: {item['id']}, Combustível: {item['tipo_combustivel']}, Anomalia: {item['improper_data']}")

# 2. Testar filtro por combustível
print("\n⛽ 2. TESTANDO FILTRO POR COMBUSTÍVEL (GASOLINA):")
response = requests.get('http://localhost:8000/api/v1/abastecimentos/?tipo_combustivel=GASOLINA&size=3')
print(f"Status: {response.status_code}")
if response.status_code == 200:
    data = response.json()
    print(f"Registros de gasolina: {len(data)}")

# 3. Testar histórico por CPF
print("\n👤 3. TESTANDO HISTÓRICO POR CPF:")
response = requests.get('http://localhost:8000/api/v1/motoristas/12345678909/historico')
print(f"Status: {response.status_code}")
if response.status_code == 200:
    data = response.json()
    print(f"Abastecimentos do CPF 12345678909: {len(data)}")

# 4. Testar criação com anomalia
print("\n🚨 4. TESTANDO DETECÇÃO DE ANOMALIA:")
payload = {
    "id_posto": 88,
    "data_hora": "2026-01-21T21:00:00",
    "tipo_combustivel": "ETANOL",
    "preco_por_litro": 12.00,  # Preço muito alto para etanol
    "volume_abastecido": 25.0,
    "cpf_motorista": "98765432100"
}

response = requests.post('http://localhost:8000/api/v1/abastecimentos/', json=payload)
print(f"Status: {response.status_code}")
if response.status_code == 200:
    data = response.json()
    print(f"Anomalia detectada: {data['improper_data']}")
    print(f"Preço: R$ {data['preco_por_litro']}")

print("\n✅ TESTES CONCLUÍDOS!")