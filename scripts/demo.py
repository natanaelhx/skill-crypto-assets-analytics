#!/usr/bin/env python3
"""
Demo interativa da skill BTC Analyst Diário
Mostra como o wizard funciona e como os 3 formatos de análise se parecem
"""

import json
from datetime import datetime

def print_header(title):
    """Printa header formatado"""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70 + "\n")

def demo_wizard_setup():
    """Demonstra o setup wizard interativo"""
    print_header("🚀 DEMO 1: SETUP WIZARD")
    
    print("Você vê isso quando executa: python3 scripts/setup_wizard.py\n")
    
    demo_config = {
        'username': 'Diego',
        'user_id': 'diego_123',
        'assets': ['BTC', 'ETH', 'SOL'],
        'analysis_type': 'completa',
        'schedule': {'time': '08:00', 'timezone': 'America/Sao_Paulo'},
        'channel': 'telegram',
        'telegram': {'chat_id': '123456789', 'topic_id': 450},
        'preferences': {
            'include_technical_details': True,
            'include_fear_greed': True
        }
    }
    
    print("📋 PASSO 1: QUEM VOCÊ É?")
    print("  Qual seu nome? → Diego")
    print("  Seu ID Telegram? → 123456789\n")
    
    print("📊 PASSO 2: QUAL ATIVO VOCÊ QUER MONITORAR?")
    print("  Suportados: BTC, ETH, SOL, XRP, ADA, DOGE, DOT, AVAX, LINK, MATIC")
    print("  Ativo #1 → BTC")
    print("  Ativo #2 → ETH")
    print("  Ativo #3 → SOL\n")
    
    print("📝 PASSO 3: COMO VOCÊ QUER RECEBER?")
    print("  1. 📝 Curta (30s) — Só decisão")
    print("  2. 📊 Completa (2min) — Bull/Bear + decisão")
    print("  3. 📈 Detalhada (5min) — Deep dive")
    print("  Escolha → 2 (COMPLETA)\n")
    
    print("⏰ PASSO 4: A QUE HORAS?")
    print("  Horário → 08:00")
    print("  Timezone → America/Sao_Paulo\n")
    
    print("📬 PASSO 5: COMO ENTREGAR?")
    print("  1. 📱 Telegram")
    print("  2. 💬 WhatsApp")
    print("  Escolha → 1 (Telegram)")
    print("  Chat ID → 123456789")
    print("  Topic ID → 450\n")
    
    print("⚙️  PASSO 6: PREFERÊNCIAS")
    print("  Detalhes técnicos? → sim")
    print("  Fear & Greed? → sim")
    print("  Funding Rate? → sim\n")
    
    print("✅ RESUMO")
    print("  Nome: Diego")
    print("  Ativos: BTC, ETH, SOL")
    print("  Análise: COMPLETA")
    print("  Horário: 08:00 BRT")
    print("  Canal: Telegram (tópico 450)\n")
    
    print("🎉 SALVO EM: config/user_config.json")
    print("   Pode alterar quando quiser!\n")
    
    return demo_config

def demo_output_formats():
    """Demonstra os 3 tipos de output"""
    print_header("📊 DEMO 2: OS 3 FORMATOS DE ANÁLISE")
    
    # Sample data
    assets = {
        'BTC': {
            'price': 69500,
            'change_24h': 2.50,
            'rsi': 42,
            'trend': 'ALTA',
            'volume_ratio': 1.2,
            'support': 68500,
            'resistance': 70200,
            'bull': {'argument': 'RSI oversold', 'target': 73000, 'confidence': 70},
            'bear': {'argument': 'Resistência pode conter', 'target': 67000, 'risk': 50},
            'decision': 'AGUARDAR'
        },
        'ETH': {
            'price': 3800,
            'change_24h': 1.80,
            'rsi': 45,
            'trend': 'ALTA',
            'volume_ratio': 1.1,
            'support': 3750,
            'resistance': 3900,
            'bull': {'argument': 'Acumulação', 'target': 4000, 'confidence': 65},
            'bear': {'argument': 'Queda', 'target': 3600, 'risk': 45},
            'decision': 'AGUARDAR'
        }
    }
    
    # FORMATO 1: CURTA
    print("1️⃣  FORMATO CURTA (30 segundos)")
    print("─" * 70)
    print("\n*📝 Diego — 06/04 | 08:00 BRT*\n")
    for asset, data in assets.items():
        dec_emoji = '🟢' if data['decision'] == 'COMPRAR' else '🟡'
        print(f"*{asset}* — ${data['price']:,.0f}")
        print(f"{dec_emoji} *{data['decision']}* | RSI {data['rsi']}")
        print(f"Alvo: ${data['bull']['target']:,.0f}\n")
    print("⚠️ Não é conselho financeiro.\n")
    
    # FORMATO 2: COMPLETA
    print("\n2️⃣  FORMATO COMPLETA (2 minutos) ⭐ RECOMENDADO")
    print("─" * 70)
    print("\n*📊 Diego — 06/04 | 08:00 BRT*\n")
    for asset, data in assets.items():
        dec_emoji = '🟡'
        print(f"*{asset}* ${data['price']:,.0f} | 24h: {data['change_24h']:+.2f}%")
        print(f"RSI: {data['rsi']} | Trend: {data['trend']} | Vol: {data['volume_ratio']}x")
        print(f"Suporte: ${data['support']:,.0f} | Resist: ${data['resistance']:,.0f}\n")
        print(f"🐂 {data['bull']['argument']} → ${data['bull']['target']:,.0f}")
        print(f"🐻 {data['bear']['argument']} → ${data['bear']['target']:,.0f}\n")
        print(f"{dec_emoji} *{data['decision']}* (68%)")
        print("─" * 70 + "\n")
    print("⚠️ Não é conselho financeiro.\n")
    
    # FORMATO 3: DETALHADA
    print("\n3️⃣  FORMATO DETALHADA (5 minutos)")
    print("─" * 70)
    print("\n*📈 ANÁLISE DETALHADA — Diego | 06/04 08:00 BRT*\n")
    for asset, data in assets.items():
        print(f"━━ *{asset}* ━━")
        print(f"💰 Preço: ${data['price']:,.2f}")
        print(f"📈 Variação 24h: {data['change_24h']:+.2f}%")
        print(f"📊 RSI(14): {data['rsi']} (🟡 NORMAL)")
        print(f"📍 Suporte: ${data['support']:,.2f}")
        print(f"📍 Resistência: ${data['resistance']:,.2f}")
        print(f"⬆️  Tendência: {data['trend']}")
        print(f"📊 Volume: {data['volume_ratio']}x da média\n")
        
        print(f"🐂 *BULL CASE*")
        print(f"{data['bull']['argument']}")
        print(f"Alvo: ${data['bull']['target']:,.2f} | Confiança: {data['bull']['confidence']}%\n")
        
        print(f"🐻 *BEAR CASE*")
        print(f"{data['bear']['argument']}")
        print(f"Alvo: ${data['bear']['target']:,.2f} | Risco: {data['bear']['risk']}%\n")
        
        print(f"🟡 *DECISÃO: {data['decision']}*")
        print(f"Confiança: 68%")
        print("━━━━━━━━━━━━━━━\n")
    
    print("⚠️ *Disclaimer:* Não é conselho financeiro. Faça DYOR.\n")

def demo_config_changes():
    """Demonstra como alterar a config"""
    print_header("🔧 DEMO 3: COMO ALTERAR CONFIGURAÇÕES")
    
    print("Sua config está em: config/user_config.json\n")
    
    print("OPÇÃO 1: Executar wizard de novo")
    print("  $ python3 scripts/setup_wizard.py")
    print("  (Vai sobrescrever config anterior)\n")
    
    print("OPÇÃO 2: Editar JSON diretamente")
    print("  $ nano config/user_config.json\n")
    
    print("Exemplos de alterações:\n")
    
    print("📊 Mudar ativos:")
    print('  "assets": ["BTC", "XRP", "DOGE"]  (máx 3)')
    print()
    
    print("📝 Mudar tipo de análise:")
    print('  "analysis_type": "curta"          // ou "completa" ou "detalhada"')
    print()
    
    print("⏰ Mudar horário:")
    print('  "schedule": {"time": "14:30", "timezone": "America/Sao_Paulo"}')
    print()
    
    print("📬 Mudar canal:")
    print('  "channel": "whatsapp"  // ou "telegram"')
    print('  "whatsapp": {"group_id": "120363136035311553@g.us"}')
    print()
    
    print("⚙️  Mudar preferências:")
    print('  "include_fear_greed": false  // desabilita Fear & Greed')
    print('  "include_dominance": true    // ativa Dominância BTC')
    print()

def main():
    """Main demo"""
    print("\n")
    print("█" * 70)
    print("█" + " " * 68 + "█")
    print("█" + "  🚀 BTC ANALYST DIÁRIO — DEMO INTERATIVA".ljust(67) + "█")
    print("█" + " " * 68 + "█")
    print("█" * 70)
    
    # Demo 1
    demo_wizard_setup()
    
    # Demo 2
    demo_output_formats()
    
    # Demo 3
    demo_config_changes()
    
    # Summary
    print_header("✅ PRÓXIMOS PASSOS")
    
    print("1. Leia START_HERE.md para guia completo")
    print("2. Execute: python3 scripts/setup_wizard.py")
    print("3. Execute: python3 scripts/analyzer_v2.py")
    print("4. Teste os 3 formatos de análise")
    print("5. Configure seu cron job (08:00 BRT diariamente)")
    print()
    print("Documentação:")
    print("  • START_HERE.md — Guia passo-a-passo")
    print("  • SKILL.md — Documentação técnica")
    print("  • BTC-ANALYST-DIARIO-PRD.html — Visual no browser")
    print()

if __name__ == '__main__':
    main()
