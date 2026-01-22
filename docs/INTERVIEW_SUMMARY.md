# Resumo para entrevista (explicações rápidas)

## 1) Decisões técnicas principais
- **Async end‑to‑end**: FastAPI + SQLAlchemy async para lidar com alta concorrência sem bloquear o servidor.
- **Alembic**: versionamento do schema para garantir migrações controladas em qualquer ambiente.
- **Docker Compose**: sobe banco e API; o `alembic upgrade head` roda antes do app.
- **API Key no POST**: proteção simples para ingestão de dados sensíveis.
- **Ruff + Black**: qualidade consistente e feedback rápido.

## 2) Regra de anomalia (25%)
- Busca média histórica por tipo de combustível.
- Se não houver histórico, usa médias fixas.
- Marca `improper_data = true` quando o preço é **> 1.25 × média**.

## 3) Fluxo de dados (camadas)
1. **Router** recebe a requisição.
2. **Schema** valida tipo e CPF.
3. **Service** aplica regra de anomalia.
4. **Repository** executa operações no banco.

## 4) Health check
- Endpoint `/health` retorna status da API e do banco.

## 5) Testes
- Testa validação de CPF e regra de anomalia.
- Rodado com Pytest.

## 6) Pontos para comentar na entrevista
- Por que preferi async e quando ele faz diferença.
- Como a regra de anomalia poderia evoluir (média móvel, percentil, etc.).
- Como garantir segurança para ingestão (API key, rate limit, logs).
