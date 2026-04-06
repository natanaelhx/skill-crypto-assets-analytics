# 📊 Crypto Assets Analytics

**Análise técnica personalizada e exclusiva de criptoativos com decisão clara**

Executa diariamente no **horário que você escolher**, coleta dados de 5 APIs públicas (sem autenticação) para seus **ativos personalizados** e gera análise exclusivamente adaptada com **Bull Case + Bear Case + Decisão** (COMPRAR/AGUARDAR/EVITAR).

---

## 🎯 O Que Faz

1. **Coleta de dados em tempo real** (5 APIs públicas)
   - CoinGecko: Preço BTC, dominância, market cap
   - Binance: 20 velas 4h, funding rate
   - Alternative.me: Fear & Greed Index

2. **Cálculos técnicos**
   - RSI(14) baseado em Python puro
   - Suporte = mínima das 20 velas
   - Resistência = máxima das 20 velas
   - Tendência (ALTA/BAIXA)
   - Volume relativo (atual vs média)

3. **Análise completa**
   - Bull Case com argumento numérico + alvo
   - Bear Case com risco numérico + alvo
   - Decisão (COMPRAR/AGUARDAR/EVITAR) com % confiança

4. **Entrega em 2 canais**
   - **Telegram**: Tópico 450 (Trading) — 08:00 BRT
   - **WhatsApp**: Grupo Club Avisos — 08:05 BRT

---

## 📋 Dados Coletados para SUA Análise

| Fonte | Endpoint | O Que Retorna | Timeout |
|-------|----------|---------------|---------|
| **CoinGecko** | `/simple/price` | Preço (seu ativo), 24h%, market cap | 5s |
| **Binance** | `/fapi/v1/klines` | 20 candles 4h (OHLCV exclusivos) | 5s |
| **Binance** | `/fapi/v1/fundingRate` | Taxa de funding (seu ativo) | 5s |
| **CoinGecko** | `/global` | Dominância BTC (se escolhido) | 5s |
| **Alt.me** | `/fng/` | Fear & Greed Index (se escolhido) | 5s |

**Total:** ~25 segundos de coleta exclusiva (sequencial com retry)

---

## 🔄 Fluxo Completo

```
08:00 BRT (Cron)
    ↓
Fetch 5 APIs (sequencial)
    ↓
Python: Calc RSI + Suporte/Resistência + Volume
    ↓
Gerar Bull Case (argumento + alvo)
    ↓
Gerar Bear Case (risco + alvo)
    ↓
Decisão (COMPRAR/AGUARDAR/EVITAR)
    ↓
Format MarkdownV2 (Telegram)
    ↓
Send Telegram (08:00 BRT)
Send WhatsApp (08:05 BRT)
    ↓
Salvar JSON em /tmp/btc_analysis.json
```

---

## 📝 Formato da Mensagem

```
*📊 BTC — DD/MM | HH:MM BRT*
$69500 | 24h: +2.50% | 😱 Medo: 35/100
Dom: 48.3% | RSI: 42 | Funding: +0.005%
Tend: ALTA | Suporte: $68500 | Resist: $70200 | Vol: 1.2x média

*🐂 Bull Case*
RSI está em 42 (zona de acúmulo). Suporte em $68500 oferece boa margem de segurança.
Alvo: $73000

*🐻 Bear Case*
Resistência em $70200 pode conter o upside. Se quebrar para baixo, alvo $67000.
Alvo: $67000

*🎯 Decisão: 🟡 AGUARDAR*
Confiança 65% | Preço em consolidação. Aguardar rompimento claro para melhor entrada.
⚠️ Não é conselho financeiro.
```

---

## 🔧 Requisitos

- **Python 3.8+** (para RSI e cálculos)
- **HTTPS outbound** (para APIs públicas)
- **Timeout mínimo:** 30 segundos
- **RAM:** 128 MB
- **SO:** Debian 12 (OpenClaw padrão)

---

## 📦 Dependências

```
requests>=2.28.0    # HTTP calls para APIs
```

**Instalação:**
```bash
pip install requests
```

---

## ⚙️ Cron Job

**Job ID:** `f4348bd7` (Telegram) + `6e6e34b6` (WhatsApp)

**Schedule:**
```cron
0 8 * * * # 08:00 BRT todos os dias
```

**Timeout:** 300 segundos (5 minutos)

**Sessão:** Isolada (sem subagentes)

**Modelo:** Claude Sonnet 4.6 (para análise completa)

---

## 📤 Entrega Exclusiva Para Você

### Telegram
- **Canal:** Você escolhe (chat privado ou tópico)
- **Horário:** Você escolhe (padrão 08:00 BRT)
- **Formato:** MarkdownV2 otimizado

### WhatsApp
- **Grupo:** Você especifica (seu grupo pessoal)
- **Horário:** Você escolhe (padrão 08:05 BRT)
- **Formato:** Markdown personalizado

---

## 🚫 Fora do Escopo

- ❌ Análise de altcoins (apenas BTC)
- ❌ Sinais de entrada com preço exato
- ❌ Gestão de posições ou stop loss
- ❌ APIs pagas ou restritas por key
- ❌ Histórico acumulado ou backtesting
- ❌ Subagentes (tudo na mesma sessão)

---

## 💾 Sua Análise Exclusiva

Sua análise personalizada é salva em JSON em `/tmp/btc_analysis_v2.json`:

```json
{
  "timestamp": "2026-04-06T08:00:00.000000",
  "price": 69500,
  "rsi": 42.5,
  "bull_case": {
    "argument": "RSI está em 42 (zona de acúmulo)...",
    "target": 73000,
    "confidence": 70
  },
  "bear_case": {
    "argument": "Resistência em $70200...",
    "target": 67000,
    "risk": 60
  },
  "decision": {
    "decision": "AGUARDAR",
    "confidence": 65,
    "rationale": "Preço em consolidação..."
  }
}
```

---

## 🔍 Exemplos de Análise

### Setup 1: RSI Oversold
```
RSI: 28
Fear & Greed: 22 (Pânico)
Funding: -0.015% (shorts caros)

Decisão: 🟢 COMPRAR
Confiança: 75%
Racional: Oversold extremo com suporte firme. Setup de reversão clara.
```

### Setup 2: RSI Overbought
```
RSI: 78
Fear & Greed: 82 (Ganância extrema)
Funding: +0.008% (longs caros)

Decisão: 🔴 EVITAR
Confiança: 72%
Racional: Overbought extremo. Aguarde correção antes de nova compra.
```

### Setup 3: Consolidação
```
RSI: 48-52
Fear & Greed: 48-52 (Neutro)
Funding: 0.000% (equilibrado)

Decisão: 🟡 AGUARDAR
Confiança: 55%
Racional: Preço em consolidação. Aguardar rompimento claro.
```

---

## 🐛 Troubleshooting

### "API timeout"
→ Aumentar timeout em analyzer.py de 5s para 10s
→ Verificar conexão HTTPS

### "RSI calculation error"
→ Garantir que temos >= 14 velas
→ Verificar que CoinGecko/Binance retornaram dados válidos

### "Message not sent"
→ Verificar token Telegram e WhatsApp
→ Verificar ID do tópico (450) e grupo (Club Avisos)

---

## 📊 Stack Técnica

- **Exec:** OpenClaw cron job (isolado)
- **Coleta:** `curl` (or Python `requests`)
- **Cálculos:** Python 3 puro (sem pandas/numpy)
- **Análise:** Claude Sonnet 4.6 (opcional, para Bull/Bear nuançado)
- **Entrega:** OpenClaw `message` tool

---

## 🔐 Segurança

- ✅ Apenas APIs públicas (sem autenticação)
- ✅ Sem armazenamento de credenciais
- ✅ Sem dados sensíveis
- ✅ HTTPS only
- ✅ Timeout em todas as requisições

---

## 📄 Referências

- CoinGecko API: https://docs.coingecko.com/reference/simple-data
- Binance API: https://binance-docs.github.io/apidocs/
- Fear & Greed: https://alternative.me/fng/ 

---

**Versão:** 1.0.0  
**Status:** Production Ready  
**Última atualização:** 2026-04-06  
**Adaptada totalmente para sua preferência pessoal**
