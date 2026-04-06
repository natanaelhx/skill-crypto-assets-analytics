#!/usr/bin/env python3
"""
Setup Wizard para BTC Analyst Diário
Coleta preferências do usuário na primeira execução
"""

import json
import os
from datetime import datetime
from typing import Dict, Any, List

class SetupWizard:
    """Guia o usuário através das configurações iniciais"""
    
    CONFIG_FILE = '/home/node/.openclaw/workspace/skills/btc-analyst-diario/config/user_config.json'
    

    
    ANALYSIS_TYPES = {
        'curta': {
            'label': '📝 Curta (30s)',
            'description': 'Decisão + alvo. Perfeito para quick decisions.',
            'max_lines': 3
        },
        'completa': {
            'label': '📊 Completa (2min)',
            'description': 'Bull/Bear + decisão. Análise balanceada.',
            'max_lines': 8
        },
        'detalhada': {
            'label': '📈 Detalhada (5min)',
            'description': 'Completa + contexto macro + notícias. Deep dive.',
            'max_lines': 15
        }
    }
    
    def __init__(self):
        self.config = self._load_or_create_config()
    
    def _load_or_create_config(self) -> Dict[str, Any]:
        """Carrega config existente ou cria nova"""
        if os.path.exists(self.CONFIG_FILE):
            with open(self.CONFIG_FILE, 'r') as f:
                return json.load(f)
        
        return {
            'user_id': None,
            'username': None,
            'created_at': datetime.utcnow().isoformat(),
            'updated_at': datetime.utcnow().isoformat(),
            'assets': [],
            'analysis_type': None,
            'schedule': {
                'time': '08:00',
                'timezone': 'America/Sao_Paulo'
            },
            'channel': None,
            'telegram': {
                'chat_id': None,
                'topic_id': None
            },
            'whatsapp': {
                'group_id': None
            },
            'preferences': {
                'include_technical_details': True,
                'include_fear_greed': True,
                'include_funding_rate': True,
                'include_dominance': False,
                'language': 'pt-BR'
            }
        }
    
    def start_interactive_setup(self) -> Dict[str, Any]:
        """Inicia wizard interativo (para CLI/subagente)"""
        print("\n" + "="*60)
        print("🚀 BTC ANALYST DIÁRIO — SETUP WIZARD")
        print("="*60)
        print("\nVamos configurar sua análise personalizada de cripto!\n")
        
        # Step 1: Identificação
        self._step_identification()
        
        # Step 2: Escolher ativos
        self._step_choose_assets()
        
        # Step 3: Tipo de análise
        self._step_choose_analysis_type()
        
        # Step 4: Horário
        self._step_choose_schedule()
        
        # Step 5: Canal de entrega
        self._step_choose_channel()
        
        # Step 6: Preferências avançadas
        self._step_advanced_preferences()
        
        # Step 7: Confirmação
        self._step_confirmation()
        
        return self.config
    
    def _step_identification(self):
        """Passo 1: Identificação do usuário"""
        print("📋 PASSO 1: QUEM VOCÊ É?")
        print("-" * 60)
        
        name = input("Qual seu nome? (ou apelido) → ").strip()
        user_id = input("Seu ID Telegram ou WhatsApp? (opcional) → ").strip() or "user_" + str(int(datetime.now().timestamp()))
        
        self.config['username'] = name
        self.config['user_id'] = user_id
        print(f"✓ Bem-vindo, {name}!\n")
    
    def _step_choose_assets(self):
        """Passo 2: Escolher até 3 ativos com validação em tempo real"""
        print("📊 PASSO 2: QUAL ATIVO VOCÊ QUER MONITORAR?")
        print("-" * 60)
        print("Digite o ticker correto (ex: BTC, ETH, SOL, XRP, ADA, etc)")
        print("Máximo 3 ativos. Cada ticker será validado em tempo real.\n")
        
        # Importar validador
        from ticker_validator import InteractiveTickerInput
        
        ticker_input = InteractiveTickerInput()
        chosen = ticker_input.input_multiple_tickers(max_assets=3)
        
        self.config['assets'] = chosen
        print(f"\n✓ Você vai receber análise de: {', '.join(chosen)}\n")
    
    def _step_choose_analysis_type(self):
        """Passo 3: Tipo de análise (curta/completa/detalhada)"""
        print("📝 PASSO 3: COMO VOCÊ QUER RECEBER A ANÁLISE?")
        print("-" * 60)
        
        for i, (key, info) in enumerate(self.ANALYSIS_TYPES.items(), 1):
            print(f"  {i}. {info['label']}")
            print(f"     {info['description']}\n")
        
        choice = input("Escolha (1/2/3) ou (curta/completa/detalhada) → ").strip().lower()
        
        if choice in ['1', 'curta']:
            self.config['analysis_type'] = 'curta'
        elif choice in ['2', 'completa']:
            self.config['analysis_type'] = 'completa'
        elif choice in ['3', 'detalhada']:
            self.config['analysis_type'] = 'detalhada'
        else:
            self.config['analysis_type'] = 'completa'  # Default
        
        print(f"\n✓ Análise selecionada: {self.config['analysis_type'].upper()}\n")
    
    def _step_choose_schedule(self):
        """Passo 4: Horário de recebimento"""
        print("⏰ PASSO 4: A QUE HORAS QUER RECEBER?")
        print("-" * 60)
        
        time_input = input("Horário (HH:MM, padrão 08:00) → ").strip() or "08:00"
        timezone = input("Timezone (padrão America/Sao_Paulo) → ").strip() or "America/Sao_Paulo"
        
        self.config['schedule']['time'] = time_input
        self.config['schedule']['timezone'] = timezone
        
        print(f"\n✓ Você receberá a análise às {time_input} BRT\n")
    
    def _step_choose_channel(self):
        """Passo 5: Canal de entrega (Telegram ou WhatsApp)"""
        print("📬 PASSO 5: COMO VOCÊ QUER RECEBER?")
        print("-" * 60)
        print("  1. 📱 Telegram")
        print("  2. 💬 WhatsApp")
        
        choice = input("\nEscolha (1/2) ou (telegram/whatsapp) → ").strip().lower()
        
        if choice in ['1', 'telegram']:
            self.config['channel'] = 'telegram'
            chat_id = input("  Cole seu chat ID Telegram → ").strip()
            topic_id = input("  ID do tópico (opcional) → ").strip() or None
            self.config['telegram']['chat_id'] = chat_id
            self.config['telegram']['topic_id'] = topic_id
            print(f"\n✓ Telegram configurado (chat: {chat_id})")
        
        elif choice in ['2', 'whatsapp']:
            self.config['channel'] = 'whatsapp'
            group_id = input("  Cole seu ID de grupo WhatsApp → ").strip()
            self.config['whatsapp']['group_id'] = group_id
            print(f"\n✓ WhatsApp configurado (grupo: {group_id})")
        
        else:
            self.config['channel'] = 'telegram'  # Default
        
        print()
    
    def _step_advanced_preferences(self):
        """Passo 6: Preferências avançadas"""
        print("⚙️  PASSO 6: PREFERÊNCIAS AVANÇADAS (Enter para padrão)")
        print("-" * 60)
        
        tech = input("Incluir detalhes técnicos? (s/n, padrão s) → ").strip().lower()
        self.config['preferences']['include_technical_details'] = tech != 'n'
        
        fg = input("Incluir Fear & Greed Index? (s/n, padrão s) → ").strip().lower()
        self.config['preferences']['include_fear_greed'] = fg != 'n'
        
        fr = input("Incluir Funding Rate? (s/n, padrão s) → ").strip().lower()
        self.config['preferences']['include_funding_rate'] = fr != 'n'
        
        dom = input("Incluir Dominância BTC? (s/n, padrão n) → ").strip().lower()
        self.config['preferences']['include_dominance'] = dom == 's'
        
        print("\n✓ Preferências salvas\n")
    
    def _step_confirmation(self):
        """Passo 7: Confirmação"""
        print("✅ RESUMO DA CONFIGURAÇÃO")
        print("="*60)
        print(f"Nome: {self.config['username']}")
        print(f"Ativos: {', '.join(self.config['assets'])}")
        print(f"Análise: {self.config['analysis_type'].upper()}")
        print(f"Horário: {self.config['schedule']['time']} ({self.config['schedule']['timezone']})")
        print(f"Canal: {self.config['channel'].upper()}")
        print(f"Detalhes técnicos: {'Sim' if self.config['preferences']['include_technical_details'] else 'Não'}")
        print("="*60)
        
        confirm = input("\n✓ Está tudo certo? (s/n) → ").strip().lower()
        
        if confirm == 's':
            self.save()
            print("\n🎉 Configuração salva! Pronto para começar!")
        else:
            print("\n🔄 Vamos reconfigurar...")
            self.config = self._load_or_create_config()
            self.start_interactive_setup()
    
    def save(self):
        """Salva config em JSON"""
        self.config['updated_at'] = datetime.utcnow().isoformat()
        os.makedirs(os.path.dirname(self.CONFIG_FILE), exist_ok=True)
        with open(self.CONFIG_FILE, 'w') as f:
            json.dump(self.config, f, indent=2)
        print(f"\n✓ Configuração salva em {self.CONFIG_FILE}")
    
    def load_config(self) -> Dict[str, Any]:
        """Retorna config atual"""
        return self.config
    
    def update_asset(self, assets: List[str]):
        """Atualiza ativos (máx 3)"""
        if len(assets) > 3:
            assets = assets[:3]
        self.config['assets'] = assets
        self.save()
    
    def update_analysis_type(self, analysis_type: str):
        """Atualiza tipo de análise"""
        if analysis_type in self.ANALYSIS_TYPES:
            self.config['analysis_type'] = analysis_type
            self.save()
    
    def update_schedule(self, time: str = None, timezone: str = None):
        """Atualiza horário"""
        if time:
            self.config['schedule']['time'] = time
        if timezone:
            self.config['schedule']['timezone'] = timezone
        self.save()
    
    def update_preferences(self, key: str, value: Any):
        """Atualiza preferência"""
        if key in self.config['preferences']:
            self.config['preferences'][key] = value
            self.save()


if __name__ == '__main__':
    wizard = SetupWizard()
    wizard.start_interactive_setup()
