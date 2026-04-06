# 🚀 Crypto Assets Analytics — Getting Started

Bem-vindo! Essa skill entrega **análises técnicas personalizadas e exclusivas de criptoativos** diariamente, adaptadas totalmente para suas preferências e seus ativos. Vou guiar você pelo setup.

---

## ⚡ Quick Start (5 minutos)

### 1. **Inicie o Setup Wizard**

```bash
python3 scripts/setup_wizard.py
```

O wizard vai perguntar:

```
🚀 BTC ANALYST DIÁRIO — SETUP WIZARD
════════════════════════════════════════════════════════════

📋 PASSO 1: QUEM VOCÊ É?
Qual seu nome? (ou apelido) → Diego
Seu ID Telegram ou WhatsApp? → 123456789

📊 PASSO 2: QUAL ATIVO VOCÊ QUER MONITORAR?
Máximo 3 ativos. Opções:

  1. BTC     → Bitcoin
  2. ETH     → Ethereum
  3. SOL     → Solana
  ...

Ativo #1 (símbolo ou número, Enter para pular) → BTC
Ativo #2 (símbolo ou número, Enter para pular) → ETH
Ativo #3 (símbolo ou número, Enter para pular) → SOL

📝 PASSO 3: COMO VOCÊ QUER RECEBER A ANÁLISE?
  1. 📝 Curta (30s)
     Decisão + alvo. Perfeito para quick decisions.

  2. 📊 Completa (2min)
     Bull/Bear + decisão. Análise balanceada.

  3. 📈 Detalhada (5min)
     Completa + contexto macro + notícias. Deep dive.

Escolha (1/2/3) → 2

⏰ PASSO 4: A QUE HORAS QUER RECEBER?
Horário (HH:MM, padrão 08:00) → 08:00
Timezone (padrão America/Sao_Paulo) → America/Sao_Paulo

📬 PASSO 5: COMO VOCÊ QUER RECEBER?
  1. 📱 Telegram
  2. 💬 WhatsApp

Escolha (1/2) → 1
  Cole seu chat ID Telegram → 123456789
  ID do tópico (opcional) → 450

⚙️  PASSO 6: PREFERÊNCIAS AVANÇADAS
Incluir detalhes técnicos? (s/n, padrão s) → s
Incluir Fear & Greed Index? (s/n, padrão s) → s
Incluir Funding Rate? (s/n, padrão s) → s
Incluir Dominância BTC? (s/n, padrão n) → n

✅ RESUMO DA CONFIGURAÇÃO
════════════════════════════════════════════════════════════
Nome: Diego
Ativos: BTC, ETH, SOL
Análise: COMPLETA
Horário: 08:00 (America/Sao_Paulo)
Canal: TELEGRAM
Detalhes técnicos: Sim
════════════════════════════════════════════════════════════

✓ Está tudo certo? (s/n) → s

🎉 Configuração salva! Pronto para começar!
```

### 2. **Verificar Configuração**

Sua config foi salva em:
```
config/user_config.json
```

Você pode editar diretamente se quiser alterar algo.

### 3. **Executar Análise**

```bash
python3 scripts/analyzer_v2.py
```

Output esperado:
```
[*] Coletando dados para BTC, ETH, SOL...
  ✓ BTC
  ✓ ETH
  ✓ SOL

════════════════════════════════════════════════════════════
*📊 Diego — 06/04 | 08:00 BRT*

*BTC* $69500 | 24h: +2.50%
RSI: 42 | Trend: ALTA | Vol: 1.2x
Suporte: $68500 | Resist: $70200

🐂 RSI está em 42 (oversold). Reversão de alta é comum aqui. → $73000
🐻 Resistência em $70200 pode conter o upside. → $67000

🟡 *AGUARDAR* (65%)
────────────────────────────────────────────

*ETH* $3800 | 24h: +1.80%
...

════════════════════════════════════════════════════════════

[✓] Análise salva em /tmp/btc_analysis_v2.json
```

---

## 📋 Estrutura de Arquivos

```
btc-analyst-diario/
├── scripts/
│   ├── setup_wizard.py         ← Configuração inicial (COMECE AQUI)
│   ├── analyzer_v2.py          ← Executa sua análise personalizada
│   └── demo.py                 ← Demo interativa
├── config/
│   ├── user_config.json        ← SUA CONFIGURAÇÃO EXCLUSIVA (salvo aqui)
│   └── config.json             ← Config padrão
├── START_HERE.md               ← Você está aqui
├── SKILL.md                    ← Documentação técnica
└── BTC-ANALYST-DIARIO-PRD.html ← Documentação visual (abra no browser)
```

---

## 🎛️ Configurações Disponíveis

Depois do setup, você pode alterar via CLI ou editando `config/user_config.json`:

### **Mudar Ativos** (máx 3)
```bash
python3 scripts/setup_wizard.py
# Ou edite: config/user_config.json
# Altere: "assets": ["BTC", "ETH", "SOL"]
```

### **Mudar Tipo de Análise**
```json
"analysis_type": "curta"      // 30s — só decisão
"analysis_type": "completa"   // 2min — bull/bear
"analysis_type": "detalhada"  // 5min — deep dive
```

### **Mudar Horário**
```json
"schedule": {
  "time": "08:00",              // 08:00, 14:30, etc
  "timezone": "America/Sao_Paulo"
}
```

### **Mudar Canal**
```json
"channel": "telegram",  // ou "whatsapp"
"telegram": {
  "chat_id": "123456789",
  "topic_id": 450         // opcional
}
```

### **Preferências Avançadas**
```json
"preferences": {
  "include_technical_details": true,
  "include_fear_greed": true,
  "include_funding_rate": true,
  "include_dominance": false,
  "language": "pt-BR"
}
```

---

## 📊 Tipos de Análise Explicados

### **1. CURTA (30 segundos)**
Perfeito para quem está sempre ocupado. Só a essência:

```
*BTC* — $69500
🟡 *AGUARDAR* | RSI 42
Alvo: $73000
```

**Ideal para:** Trade rápido, decisões ágeis

### **2. COMPLETA (2 minutos)** ⭐ Recomendado
Equilíbrio entre detalhe e velocidade:

```
*BTC* $69500 | 24h: +2.50%
RSI: 42 | Trend: ALTA | Vol: 1.2x
Suporte: $68500 | Resist: $70200

🐂 RSI está em 42 (oversold). Reversão de alta é comum aqui.
Alvo: $73000

🐻 Resistência em $70200 pode conter o upside.
Alvo: $67000

🟡 *AGUARDAR* (65%)
```

**Ideal para:** Day trader, swing trader, investidor ativo

### **3. DETALHADA (5 minutos)**
Análise completa com máximo detalhe:

```
━━ *BTC* ━━
💰 Preço: $69500.00
📈 Variação 24h: +2.50%
📊 RSI(14): 42.00 (🟡 NORMAL)
📍 Suporte: $68500.00
📍 Resistência: $70200.00
⬆️  Tendência: ALTA
📊 Volume: 1.2x da média

🐂 *BULL CASE*
RSI está em 42 (zona de acúmulo). Suporte oferece boa entrada.
Alvo: $73000.00 | Confiança: 70%

🐻 *BEAR CASE*
Resistência pode conter o upside. Se quebrar para baixo, queda.
Alvo: $67000.00 | Risco: 50%

🟢 *DECISÃO: COMPRAR*
Confiança: 75%
━━━━━━━━━━━━━━━
```

**Ideal para:** Análise profunda, documentação, aprendizado

---

## 🔧 Troubleshooting

### **"Config file not found"**
→ Execute `python3 scripts/setup_wizard.py` primeiro

### **"API timeout"**
→ Verifique sua conexão HTTPS/internet
→ Tente executar de novo em alguns segundos

### **"Invalid asset"**
→ Assets suportados: BTC, ETH, SOL, XRP, ADA, DOGE, DOT, AVAX, LINK, MATIC

### **"RSI calculation error"**
→ Garanta que a API Binance retornou 20+ candles
→ Tente novamente em alguns minutos

---

## 📚 Leia a Documentação Completa

Para entender a tecnologia por trás:

1. **SKILL.md** — Como funciona, o que coleta, indicadores
2. **BTC-ANALYST-DIARIO-PRD.html** — Abra no navegador para ver visual completo

---

## ✅ Próximas Etapas

1. ✅ Execute `python3 scripts/setup_wizard.py`
2. ✅ Teste com `python3 scripts/analyzer_v2.py`
3. ✅ Configure seu cron job (veja SKILL.md para instruções OpenClaw)
4. ✅ Receba análises diárias no seu horário!

---

**Pronto? Comece agora:**

```bash
python3 scripts/setup_wizard.py
```

Se tiver dúvidas, veja SKILL.md ou BTC-ANALYST-DIARIO-PRD.html.

Bom trading! 📈
