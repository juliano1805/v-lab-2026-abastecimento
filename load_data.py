import os
import random
import time
from datetime import datetime, timedelta

import requests
from faker import Faker
from validate_docbr import CPF

# Configurações do teste
API_URL = "http://localhost:8000/api/v1/abastecimentos/"  # Adicionado barra final
API_KEY = os.getenv("API_KEY", "vlab-api-key-2026-secure")
TOTAL_REQUESTS = 100  # Quantidade otimizada para teste
DELAY_BETWEEN_REQUESTS = 0.05  # Delay para não sobrecarregar

# Geradores de dados
fake = Faker("pt_BR")
cpf_gen = CPF()

# Dados realistas
COMBUSTIVEIS = ["GASOLINA", "ETANOL", "DIESEL"]

def gerar_payload():
    """Gera um payload realístico para teste de abastecimento"""
    # Preços típicos por litro (valores de 2026)
    precos_base = {
        "GASOLINA": random.uniform(5.50, 7.20),
        "ETANOL": random.uniform(3.80, 5.50),
        "DIESEL": random.uniform(4.80, 6.50)
    }
    
    combustivel = random.choice(COMBUSTIVEIS)
    volume = round(random.uniform(10, 80), 2)
    preco = round(precos_base[combustivel], 2)
    
    # Data entre hoje e 30 dias atrás
    data_base = datetime.now() - timedelta(days=random.randint(0, 30))
    
    return {
        "id_posto": random.randint(1, 50),
        "data_hora": data_base.isoformat(),
        "tipo_combustivel": combustivel,
        "preco_por_litro": preco,
        "volume_abastecido": volume,
        "cpf_motorista": cpf_gen.generate()
    }

def executar_teste_carga():
    """Executa o teste de carga na API"""
    print("🚀 Iniciando teste de carga...")
    print(f"📊 Total de requisições: {TOTAL_REQUESTS}")
    print(f"🎯 URL da API: {API_URL}")
    print("=" * 50)
    
    # Contadores
    sucessos = 0
    erros = 0
    tempos_resposta = []
    
    inicio_geral = time.time()
    
    headers = {"X-API-Key": API_KEY}

    for i in range(TOTAL_REQUESTS):
        payload = gerar_payload()
        
        try:
            inicio_req = time.time()
            response = requests.post(
                API_URL, json=payload, headers=headers, timeout=10
            )
            tempo_resposta = time.time() - inicio_req
            tempos_resposta.append(tempo_resposta)
            
            if response.status_code in (200, 201):
                sucessos += 1
                if (i + 1) % 25 == 0:  # A cada 25 requisições
                    print(f"✅ Progresso: {i + 1}/{TOTAL_REQUESTS}")
            else:
                erros += 1
                print(f"❌ Erro {response.status_code}")
                
        except requests.exceptions.RequestException:
            erros += 1
        
        time.sleep(DELAY_BETWEEN_REQUESTS)
    
    fim_geral = time.time()
    tempo_total = fim_geral - inicio_geral
    
    # Relatório
    print("\n" + "=" * 50)
    print("📈 RESULTADO DO TESTE")
    print("=" * 50)
    print(f"✅ Sucessos: {sucessos}")
    print(f"❌ Erros: {erros}")
    print(f"📊 Taxa de sucesso: {(sucessos/TOTAL_REQUESTS)*100:.1f}%")
    print(f"⏱️  Tempo total: {tempo_total:.1f}s")
    print(f"🚀 Req/segundo: {TOTAL_REQUESTS/tempo_total:.1f}")
    
    if tempos_resposta:
        tempo_medio = sum(tempos_resposta) / len(tempos_resposta)
        print(f"📏 Tempo médio: {tempo_medio*1000:.0f}ms")
    
    return sucessos > 0

def main():
    """Função principal do teste"""
    print("🧪 TESTE DE CARGA - SISTEMA DE ABASTECIMENTO")
    print("=" * 50)
    
    # Verificar se a API está no ar usando health check
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            health_data = response.json()
            print(f"✅ API online! Status: {health_data.get('status')}")
        else:
            print("❌ API não está respondendo corretamente")
            return
    except requests.exceptions.RequestException:
        print("❌ API não está acessível em http://localhost:8000/")
        print("💡 Execute: docker-compose up --build")
        return
    
    # Executar teste
    sucesso = executar_teste_carga()
    
    print("\n🏁 Teste finalizado!")
    if sucesso:
        print("🎉 API funcionando corretamente!")
    else:
        print("🚨 Verifique problemas na API")

if __name__ == "__main__":
    main()