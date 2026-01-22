#!/usr/bin/env python3
"""
Script personalizado para testar a API de abastecimento
"""
import requests
from validate_docbr import CPF
from datetime import datetime

# Configurações
API_BASE = "http://localhost:8000"
cpf_gen = CPF()

def test_health():
    """Testa o health check"""
    response = requests.get(f"{API_BASE}/health")
    print(f"Health Check: {response.status_code} - {response.json()}")

def create_abastecimento():
    """Cria um abastecimento de exemplo"""
    payload = {
        "id_posto": 1,
        "data_hora": datetime.now().isoformat(),
        "tipo_combustivel": "GASOLINA",
        "preco_por_litro": 6.50,
        "volume_abastecido": 25.0,
        "cpf_motorista": cpf_gen.generate()
    }
    
    response = requests.post(f"{API_BASE}/api/v1/abastecimentos/", json=payload)
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Abastecimento criado: ID {data['id']}")
        return data['id']
    else:
        print(f"❌ Erro: {response.status_code} - {response.text}")
        return None

def list_abastecimentos():
    """Lista todos os abastecimentos"""
    response = requests.get(f"{API_BASE}/api/v1/abastecimentos/")
    if response.status_code == 200:
        data = response.json()
        print(f"📊 Total de abastecimentos: {len(data)}")
        for item in data[:5]:  # Mostra apenas os primeiros 5
            print(f"   - ID: {item['id']}, Posto: {item['id_posto']}, Combustível: {item['tipo_combustivel']}")
    else:
        print(f"❌ Erro: {response.text}")

def main():
    print("🧪 TESTE PERSONALIZADO DA API")
    print("=" * 40)
    
    # 1. Verificar saúde da API
    test_health()
    
    # 2. Criar alguns abastecimentos
    print("\n📝 Criando abastecimentos...")
    for i in range(3):
        create_abastecimento()
    
    # 3. Listar abastecimentos
    print("\n📊 Listando abastecimentos...")
    list_abastecimentos()
    
    print("\n✅ Teste concluído!")

if __name__ == "__main__":
    main()