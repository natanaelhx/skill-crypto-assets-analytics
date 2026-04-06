# 🔍 Validação de Tickers — Crypto Assets Analytics

**Versão:** 2.1.0  
**Feature:** Validação em tempo real de tickers de criptomoedas  
**Status:** ✅ Ativo e testado  

---

## O Que É

Quando você rodar o setup wizard, **cada ticker que você digitar será validado automaticamente** contra múltiplas fontes:

1. **Banco local** — 15+ ativos pré-validados (rápido)
2. **CoinGecko API** — Base de dados global de criptomoedas
3. **Binance Futures API** — Pares negociáveis na Binance

Se o ticker for válido, você vê ✓. Se for inválido, recebe ❌ + sugestões de ativos similares.

---

## Como Funciona

### Setup Wizard com Validação

```bash
$ python3 scripts/setup_wizard.py
```

**Passo 2: Escolher ativos**

```
📊 PASSO 2: QUAL ATIVO VOCÊ QUER MONITORAR?
────────────────────────────────────────────────────────
Digite o ticker correto (ex: BTC, ETH, SOL, XRP, ADA, etc)
Máximo 3 ativos. Cada ticker será validado em tempo real.

📊 ESCOLHA SEUS ATIVOS (máximo 3)
──────────────────────────────────────────────────
Exemplos válidos: BTC, ETH, SOL, XRP, ADA, DOGE, DOT, AVAX, LINK, MATIC, LTC, BCH, etc
Digite Enter para pular um ativo


📊 Ativo #1 (exemplo: BTC, ETH, SOL) → BTC
✓ BTC validado (banco local)
  📈 Nome: Bitcoin
  💵 Preço: $69500.00

✓

📊 Ativo #2 (exemplo: BTC, ETH, SOL) → XRP
✓ XRP validado (banco local)
  📈 Nome: Ripple

📊 Ativo #3 (exemplo: BTC, ETH, SOL) → XYZ
❌ Ticker 'XYZ' não encontrado em CoinGecko nem em Binance

💡 Você quis dizer? XYZABC (nenhuma sugestão similar)
```

---

## Ativos Suportados (Banco Local)

Tickers **pré-validados** (validação instantânea, sem API calls):

| Ticker | Nome | Status |
|--------|------|--------|
| BTC | Bitcoin | ✅ Validado |
| ETH | Ethereum | ✅ Validado |
| SOL | Solana | ✅ Validado |
| XRP | Ripple | ✅ Validado |
| ADA | Cardano | ✅ Validado |
| DOGE | Dogecoin | ✅ Validado |
| DOT | Polkadot | ✅ Validado |
| AVAX | Avalanche | ✅ Validado |
| LINK | Chainlink | ✅ Validado |
| MATIC | Polygon | ✅ Validado |
| LTC | Litecoin | ✅ Validado |
| BCH | Bitcoin Cash | ✅ Validado |
| XLM | Stellar | ✅ Validado |
| ATOM | Cosmos | ✅ Validado |
| NEAR | Near Protocol | ✅ Validado |

---

## Outros Tickers (Fora do Banco Local)

Você pode usar **qualquer ticker válido**. Se não estiver no banco local, o sistema valida contra:

- **CoinGecko** — Consulta a API publica (5s timeout)
- **Binance Futures** — Verifica se existe par USDT (5s timeout)

### Exemplos válidos:

- ✅ `UNI` (Uniswap) — Não no banco, mas existe em CoinGecko
- ✅ `AAVE` (Aave) — Não no banco, mas existe em CoinGecko
- ✅ `SHIB` (Shiba Inu) — Não no banco, mas existe em Binance
- ✅ `PEPE` (Pepe) — Novo token, mas existe em CoinGecko
- ❌ `XYZZZZ` — Não existe em lugar nenhum

---

## Validação em Tempo Real

### Processo

1. **Você digita o ticker** → `ETH`
2. **Sistema verifica:**
   - ✅ Está no banco local? → SIM → Valida instantaneamente
   - ❌ Não está → Consulta CoinGecko (5s)
   - ❌ Não encontrou → Consulta Binance (5s)
   - ❌ Não encontrou → Retorna erro + sugestões

3. **Se válido:** ✓ Aceita e passa para próximo ativo
4. **Se inválido:** ❌ Mostra erro e pede novo ticker

### Exemplos

**Ticker válido (banco local — rápido)**
```
📊 Ativo #1 → BTC
✓ BTC validado (banco local)
  📈 Nome: Bitcoin
```
**Tempo:** Instantâneo (<100ms)

**Ticker válido (CoinGecko — moderado)**
```
📊 Ativo #1 → AAVE
✓ AAVE validado (CoinGecko)
  📈 Nome: Aave
```
**Tempo:** ~5 segundos

**Ticker inválido**
```
📊 Ativo #1 → FAKE123
❌ Ticker 'FAKE123' não encontrado em CoinGecko nem em Binance

💡 Você quis dizer? [sugestões similares]
```
**Tempo:** ~10 segundos

---

## Implementação

### Arquivo Principal

**`ticker_validator.py`** (10.2 KB)

```python
class TickerValidator:
    """Valida tickers contra múltiplas APIs"""
    
    # Banco local pré-validado
    KNOWN_ASSETS = {
        'BTC': {'name': 'Bitcoin', 'symbol': 'BTC', ...},
        'ETH': {'name': 'Ethereum', 'symbol': 'ETH', ...},
        ...
    }
    
    def validate_ticker(ticker: str) -> (bool, str, dict):
        """Valida um ticker, retorna (is_valid, message, data)"""
        
    def suggest_similar_tickers(ticker: str) -> list:
        """Sugere tickers similares (fuzzy match)"""
```

### Integração com Setup Wizard

**`setup_wizard.py`** — Passo 2 atualizado

```python
def _step_choose_assets(self):
    from ticker_validator import InteractiveTickerInput
    
    ticker_input = InteractiveTickerInput()
    assets = ticker_input.input_multiple_tickers(max_assets=3)
    self.config['assets'] = assets
```

---

## Casos de Uso

### ✅ O que funciona

**Digitar ticker válido**
```
📊 Ativo #1 → BTC
✓ Validado!
```

**Digitar ticker do Binance Futures**
```
📊 Ativo #1 → SHIB
✓ SHIBUSDT validado em Binance Futures
```

**Digitar novo token (CoinGecko)**
```
📊 Ativo #1 → PEPE
✓ PEPE validado em CoinGecko
```

**Pular um ativo**
```
📊 Ativo #2 → [Enter]
⏭️  Pulando este ativo
```

**Corrigir digitação**
```
📊 Ativo #1 → BTCCC
❌ Não encontrado

💡 Você quis dizer? BTC
📊 Ativo #1 → BTC
✓ Validado!
```

### ❌ O que não funciona

**Ticker inexistente**
```
📊 Ativo #1 → FAKECOIN
❌ Não encontrado em CoinGecko nem em Binance
```

**Símbolo da moeda tradicional**
```
📊 Ativo #1 → USD
❌ Não encontrado (USD é moeda fiat, não cripto)
```

**Espaços ou caracteres especiais**
```
📊 Ativo #1 → BTC USD
❌ Não encontrado
```

---

## Dados Retornados

Quando um ticker é validado, você recebe:

```json
{
  "name": "Bitcoin",
  "symbol": "BTC",
  "coingecko": "bitcoin",
  "price_usd": 69500.00,
  "market_cap": 1357425000000
}
```

Ou (se de Binance):

```json
{
  "name": "Bitcoin",
  "symbol": "BTC",
  "binance_pair": "BTCUSDT",
  "price_usdt": 69500.00,
  "change_24h": 2.50
}
```

---

## Troubleshooting

### "API timeout"
→ Conexão internet instável
→ Tente novamente em alguns segundos
→ Ou use um ticker do banco local (BTC, ETH, SOL, etc)

### "Não encontrado"
→ Ticker digitado incorretamente
→ Ou não existe em lugar nenhum
→ Verifique sugestões ou use banco local

### "Sugestões aparecem vazias"
→ Significa que não há tickers similares
→ Procure o ticket correto no CoinGecko ou Binance

---

## Performance

| Fonte | Tempo | Tipo |
|-------|-------|------|
| Banco local | <100ms | Instantâneo |
| CoinGecko | ~5s | API pública |
| Binance | ~5s | API pública |

**Total máximo por ticker:** ~10 segundos (se precisar de todas as 3 fontes)

---

## Futuras Melhorias

- [ ] Cache de API requests (evitar chamadas repetidas)
- [ ] Autocomplete de tickers (sugestões enquanto digita)
- [ ] Busca por nome completo (não só ticker)
- [ ] Integração com DEX (tokens de exchange descentralizado)

---

## Resumo

✅ **Validação automática em tempo real**  
✅ **15+ ativos pré-validados (rápido)**  
✅ **Suporte a qualquer ticker válido global**  
✅ **Sugestões quando digita errado**  
✅ **Totalmente integrado ao setup wizard**  

---

**Status:** ✅ Funcionando  
**Testado:** Sim  
**Pronto para uso:** SIM!
