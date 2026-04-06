#!/usr/bin/env python3
"""
BTC Analyst Diário v2 — Multi-usuário e Configurável
Carrega preferências do usuário e entrega análise personalizada
"""

import requests
import json
import sys
from datetime import datetime, timedelta
from typing import Dict, Any, Tuple, List
import statistics
import os

class UserConfig:
    """Carrega e gerencia configuração do usuário"""
    
    def __init__(self, config_file='/home/node/.openclaw/workspace/skills/btc-analyst-diario/config/user_config.json'):
        self.config_file = config_file
        self.config = self._load()
    
    def _load(self) -> Dict[str, Any]:
        """Carrega arquivo JSON de config"""
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r') as f:
                return json.load(f)
        return self._default_config()
    
    def _default_config(self) -> Dict[str, Any]:
        """Config padrão se arquivo não existe"""
        return {
            'username': 'User',
            'assets': ['BTC'],
            'analysis_type': 'completa',
            'schedule': {'time': '08:00', 'timezone': 'America/Sao_Paulo'},
            'channel': 'telegram',
            'preferences': {
                'include_technical_details': True,
                'include_fear_greed': True,
                'include_funding_rate': True
            }
        }
    
    def get(self, key: str, default=None):
        """Get config value"""
        return self.config.get(key, default)
    
    def get_assets(self) -> List[str]:
        """Get list of assets to monitor (max 3)"""
        assets = self.config.get('assets', ['BTC'])
        return assets[:3]
    
    def get_analysis_type(self) -> str:
        """Get analysis type: curta/completa/detalhada"""
        return self.config.get('analysis_type', 'completa')
    
    def get_username(self) -> str:
        """Get user's name"""
        return self.config.get('username', 'User')


class MultiAssetAnalyzer:
    """Analisa múltiplos ativos com dados públicos"""
    
    def __init__(self, user_config: UserConfig):
        self.user_config = user_config
        self.assets = user_config.get_assets()
        self.analysis_type = user_config.get_analysis_type()
        self.data = {}
        self.TIMEOUT = 5
    
    def fetch_all_data(self) -> bool:
        """Coleta dados para todos os ativos"""
        print(f"\n[*] Coletando dados para {', '.join(self.assets)}...")
        
        for asset in self.assets:
            try:
                self._fetch_asset_data(asset)
                print(f"  ✓ {asset}")
            except Exception as e:
                print(f"  ✗ {asset}: {e}", file=sys.stderr)
                return False
        
        return True
    
    def _fetch_asset_data(self, asset: str):
        """Fetch data para um ativo específico"""
        symbol = f"{asset}USDT"
        
        # CoinGecko price
        price_url = f'https://api.coingecko.com/api/v3/simple/price?ids={asset.lower()}&vs_currencies=usd&include_24hr_vol=true&include_market_cap_change_24h=true'
        price_resp = requests.get(price_url, timeout=self.TIMEOUT)
        price_resp.raise_for_status()
        price_data = price_resp.json()
        
        # Binance klines
        klines_url = f'https://fapi.binance.com/fapi/v1/klines?symbol={symbol}&interval=4h&limit=20'
        klines_resp = requests.get(klines_url, timeout=self.TIMEOUT)
        klines_resp.raise_for_status()
        klines_data = klines_resp.json()
        
        # Parse data
        asset_key = asset.lower()
        if asset_key not in price_data:
            asset_key = list(price_data.keys())[0]
        
        price_info = price_data.get(asset_key, {})
        
        klines = [
            {
                'open': float(k[1]),
                'high': float(k[2]),
                'low': float(k[3]),
                'close': float(k[4]),
                'volume': float(k[7])
            }
            for k in klines_data
        ]
        
        # Store
        self.data[asset] = {
            'price': price_info.get('usd'),
            'change_24h': price_info.get('usd_24h_change'),
            'klines': klines,
            'timestamp': datetime.utcnow().isoformat()
        }
        
        # Calculate indicators
        self._calculate_indicators(asset)
    
    def _calculate_indicators(self, asset: str):
        """Calcula indicadores para um ativo"""
        closes = [k['close'] for k in self.data[asset]['klines']]
        highs = [k['high'] for k in self.data[asset]['klines']]
        lows = [k['low'] for k in self.data[asset]['klines']]
        volumes = [k['volume'] for k in self.data[asset]['klines']]
        
        self.data[asset]['rsi'] = self._calculate_rsi(closes, 14)
        self.data[asset]['support'] = min(lows)
        self.data[asset]['resistance'] = max(highs)
        self.data[asset]['trend'] = 'ALTA' if closes[-1] > closes[0] else 'BAIXA'
        self.data[asset]['volume_ratio'] = round(volumes[-1] / statistics.mean(volumes[:-1]), 2) if volumes else 1.0
    
    def _calculate_rsi(self, prices: list, period: int = 14) -> float:
        """Calcula RSI(14)"""
        deltas = [prices[i] - prices[i-1] for i in range(1, len(prices))]
        gains = [d if d > 0 else 0 for d in deltas[-period:]]
        losses = [abs(d) if d < 0 else 0 for d in deltas[-period:]]
        
        avg_gain = statistics.mean(gains) if gains else 0
        avg_loss = statistics.mean(losses) if losses else 0
        
        if avg_loss == 0:
            return 100 if avg_gain > 0 else 50
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return round(rsi, 2)
    
    def generate_analysis(self) -> Dict[str, Any]:
        """Gera análise para cada ativo"""
        analysis = {
            'timestamp': datetime.utcnow().isoformat(),
            'username': self.user_config.get_username(),
            'assets': {},
            'analysis_type': self.analysis_type
        }
        
        for asset in self.assets:
            if asset in self.data:
                analysis['assets'][asset] = self._analyze_asset(asset)
        
        return analysis
    
    def _analyze_asset(self, asset: str) -> Dict[str, Any]:
        """Análise completa de um ativo"""
        data = self.data[asset]
        rsi = data['rsi']
        price = data['price']
        
        # Bull case
        if rsi < 40:
            bull = {
                'argument': f"RSI em {rsi} (oversold). Reversão de alta é comum aqui.",
                'target': round(price * 1.05, 2),
                'confidence': 70 if rsi < 30 else 60
            }
        else:
            bull = {
                'argument': f"Suporte em ${data['support']:.2f} oferece boa entrada.",
                'target': round(price * 1.03, 2),
                'confidence': 50
            }
        
        # Bear case
        if rsi > 70:
            bear = {
                'argument': f"RSI em {rsi} (overbought). Risco de correção.",
                'target': round(price * 0.95, 2),
                'risk': 70
            }
        else:
            bear = {
                'argument': f"Resistência em ${data['resistance']:.2f} pode conter o upside.",
                'target': round(price * 0.97, 2),
                'risk': 40
            }
        
        # Decision
        if rsi < 35:
            decision = 'COMPRAR'
            confidence = 75
        elif rsi > 75:
            decision = 'EVITAR'
            confidence = 70
        elif rsi > 60:
            decision = 'AGUARDAR'
            confidence = 60
        else:
            decision = 'AGUARDAR'
            confidence = 50
        
        return {
            'price': price,
            'change_24h': data['change_24h'],
            'rsi': rsi,
            'support': round(data['support'], 2),
            'resistance': round(data['resistance'], 2),
            'trend': data['trend'],
            'volume_ratio': data['volume_ratio'],
            'bull_case': bull,
            'bear_case': bear,
            'decision': {
                'decision': decision,
                'confidence': confidence
            }
        }
    
    def format_message(self, analysis: Dict[str, Any]) -> str:
        """Formata mensagem conforme tipo de análise"""
        analysis_type = self.analysis_type
        
        if analysis_type == 'curta':
            return self._format_curta(analysis)
        elif analysis_type == 'completa':
            return self._format_completa(analysis)
        elif analysis_type == 'detalhada':
            return self._format_detalhada(analysis)
        else:
            return self._format_completa(analysis)
    
    def _format_curta(self, analysis: Dict[str, Any]) -> str:
        """Formato curto: decisão + alvo (30 segundos)"""
        now = datetime.now()
        msg = f"*📝 {self.user_config.get_username()} — {now.strftime('%d/%m | %H:%M')} BRT*\n\n"
        
        for asset, data in analysis['assets'].items():
            decision = data['decision']['decision']
            dec_emoji = '🟢' if decision == 'COMPRAR' else ('🟡' if decision == 'AGUARDAR' else '🔴')
            
            msg += f"*{asset}* — ${data['price']:.0f}\n"
            msg += f"{dec_emoji} *{decision}* | RSI {data['rsi']:.0f}\n"
            msg += f"Alvo: ${data['bull_case']['target']:.0f}\n\n"
        
        msg += "⚠️ Não é conselho financeiro."
        return msg
    
    def _format_completa(self, analysis: Dict[str, Any]) -> str:
        """Formato completo: Bull/Bear + decisão (2 min)"""
        now = datetime.now()
        msg = f"*📊 {self.user_config.get_username()} — {now.strftime('%d/%m | %H:%M')} BRT*\n\n"
        
        for asset, data in analysis['assets'].items():
            decision = data['decision']['decision']
            dec_emoji = '🟢' if decision == 'COMPRAR' else ('🟡' if decision == 'AGUARDAR' else '🔴')
            
            msg += f"*{asset}* ${data['price']:.0f} | 24h: {data['change_24h']:+.2f}%\n"
            msg += f"RSI: {data['rsi']:.0f} | Trend: {data['trend']} | Vol: {data['volume_ratio']}x\n"
            msg += f"Suporte: ${data['support']:.0f} | Resist: ${data['resistance']:.0f}\n\n"
            
            msg += f"🐂 {data['bull_case']['argument']} → ${data['bull_case']['target']:.0f}\n"
            msg += f"🐻 {data['bear_case']['argument']} → ${data['bear_case']['target']:.0f}\n\n"
            
            msg += f"{dec_emoji} *{decision}* ({data['decision']['confidence']}%)\n"
            msg += "─" * 40 + "\n\n"
        
        msg += "⚠️ Não é conselho financeiro."
        return msg
    
    def _format_detalhada(self, analysis: Dict[str, Any]) -> str:
        """Formato detalhado: Análise profunda (5 min)"""
        now = datetime.now()
        msg = f"*📈 ANÁLISE DETALHADA — {self.user_config.get_username()} | {now.strftime('%d/%m %H:%M')} BRT*\n\n"
        
        for asset, data in analysis['assets'].items():
            decision = data['decision']['decision']
            dec_emoji = '🟢' if decision == 'COMPRAR' else ('🟡' if decision == 'AGUARDAR' else '🔴')
            
            msg += f"━━ *{asset}* ━━\n"
            msg += f"💰 Preço: ${data['price']:.2f}\n"
            msg += f"📈 Variação 24h: {data['change_24h']:+.2f}%\n"
            msg += f"📊 RSI(14): {data['rsi']:.2f} "
            
            if data['rsi'] < 30:
                msg += "(🔴 OVERSOLD)"
            elif data['rsi'] > 70:
                msg += "(🔴 OVERBOUGHT)"
            else:
                msg += "(🟡 NORMAL)"
            msg += "\n"
            
            msg += f"📍 Suporte: ${data['support']:.2f}\n"
            msg += f"📍 Resistência: ${data['resistance']:.2f}\n"
            msg += f"⬆️  Tendência: {data['trend']}\n"
            msg += f"📊 Volume: {data['volume_ratio']}x da média\n\n"
            
            msg += f"🐂 *BULL CASE*\n"
            msg += f"{data['bull_case']['argument']}\n"
            msg += f"Alvo: ${data['bull_case']['target']:.2f} | Confiança: {data['bull_case']['confidence']}%\n\n"
            
            msg += f"🐻 *BEAR CASE*\n"
            msg += f"{data['bear_case']['argument']}\n"
            msg += f"Alvo: ${data['bear_case']['target']:.2f} | Risco: {data['bear_case']['risk']}%\n\n"
            
            msg += f"{dec_emoji} *DECISÃO: {decision}*\n"
            msg += f"Confiança: {data['decision']['confidence']}%\n"
            msg += "━━━━━━━━━━━━━━━\n\n"
        
        msg += "⚠️ *Disclaimer:* Não é conselho financeiro. Faça sua própria pesquisa (DYOR)."
        return msg


def main():
    """Main entry point"""
    # Load user config
    user_config = UserConfig()
    
    # Create analyzer
    analyzer = MultiAssetAnalyzer(user_config)
    
    # Fetch data
    if not analyzer.fetch_all_data():
        sys.exit(1)
    
    # Generate analysis
    analysis = analyzer.generate_analysis()
    
    # Format message
    message = analyzer.format_message(analysis)
    
    # Output
    print("\n" + "="*60)
    print(message)
    print("="*60)
    
    # Save JSON
    with open('/tmp/btc_analysis_v2.json', 'w') as f:
        json.dump(analysis, f, indent=2)
    
    print(f"\n[✓] Análise salva em /tmp/btc_analysis_v2.json")


if __name__ == '__main__':
    main()
