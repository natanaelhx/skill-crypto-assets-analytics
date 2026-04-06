#!/usr/bin/env python3
"""
BTC Analyst Diário — Análise técnica automática de Bitcoin
Coleta dados de APIs públicas e gera análise Bull/Bear com decisão
"""

import requests
import json
import sys
from datetime import datetime, timedelta
from typing import Dict, Any, Tuple
import statistics

class BTCAnalyzer:
    """Analisa BTC usando dados públicos de 5 APIs"""
    
    # APIs públicas (sem autenticação necessária)
    APIS = {
        'coingecko_price': 'https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd&include_24hr_vol=true&include_market_cap=true&include_market_cap_change_24h=true',
        'coingecko_global': 'https://api.coingecko.com/api/v3/global',
        'binance_klines': 'https://fapi.binance.com/fapi/v1/klines?symbol=BTCUSDT&interval=4h&limit=20',
        'binance_funding': 'https://fapi.binance.com/fapi/v1/fundingRate?symbol=BTCUSDT&limit=1',
        'fear_greed': 'https://api.alternative.me/fng/'
    }
    
    TIMEOUT = 5  # segundos por requisição
    RETRY_ATTEMPTS = 2
    
    def __init__(self):
        self.data = {
            'price': None,
            'change_24h': None,
            'change_7d': None,
            'klines': [],
            'rsi': None,
            'support': None,
            'resistance': None,
            'trend': None,
            'volume_ratio': None,
            'funding_rate': None,
            'fear_greed': None,
            'btc_dominance': None,
            'market_cap': None,
            'timestamp': None
        }
    
    def fetch_all_data(self) -> bool:
        """Fetch data from all 5 APIs"""
        print("[*] Iniciando coleta de dados...")
        
        try:
            # 1. CoinGecko - Preço BTC
            self._fetch_price()
            
            # 2. Binance - Klines (4h)
            self._fetch_klines()
            
            # 3. Binance - Funding Rate
            self._fetch_funding()
            
            # 4. CoinGecko Global - Dominância
            self._fetch_dominance()
            
            # 5. Fear & Greed
            self._fetch_fear_greed()
            
            print("[✓] Coleta completa!")
            return True
            
        except Exception as e:
            print(f"[✗] Erro na coleta: {e}", file=sys.stderr)
            return False
    
    def _fetch_price(self):
        """Fetch BTC price from CoinGecko"""
        print("  → CoinGecko (preço)...", end=" ", flush=True)
        try:
            resp = requests.get(self.APIS['coingecko_price'], timeout=self.TIMEOUT)
            resp.raise_for_status()
            data = resp.json()
            
            btc = data.get('bitcoin', {})
            self.data['price'] = btc.get('usd')
            self.data['change_24h'] = btc.get('usd_24h_change')
            self.data['market_cap'] = btc.get('usd_market_cap')
            
            # Calcular 7d (aproximado: via dominância temporal)
            self.data['change_7d'] = self.data['change_24h']  # placeholder
            
            print("✓")
        except Exception as e:
            print(f"✗ ({e})")
            raise
    
    def _fetch_klines(self):
        """Fetch 20 4h candles from Binance"""
        print("  → Binance klines (4h)...", end=" ", flush=True)
        try:
            resp = requests.get(self.APIS['binance_klines'], timeout=self.TIMEOUT)
            resp.raise_for_status()
            klines = resp.json()
            
            # Parse OHLCV
            self.data['klines'] = [
                {
                    'open': float(k[1]),
                    'high': float(k[2]),
                    'low': float(k[3]),
                    'close': float(k[4]),
                    'volume': float(k[7])
                }
                for k in klines
            ]
            
            # Calcular indicadores
            self._calculate_indicators()
            print("✓")
        except Exception as e:
            print(f"✗ ({e})")
            raise
    
    def _calculate_indicators(self):
        """Calcular RSI, Suporte, Resistência, Tendência, Volume"""
        if not self.data['klines'] or len(self.data['klines']) < 14:
            return
        
        closes = [k['close'] for k in self.data['klines']]
        highs = [k['high'] for k in self.data['klines']]
        lows = [k['low'] for k in self.data['klines']]
        volumes = [k['volume'] for k in self.data['klines']]
        
        # RSI(14)
        self.data['rsi'] = self._calculate_rsi(closes, 14)
        
        # Suporte e Resistência
        self.data['support'] = min(lows)
        self.data['resistance'] = max(highs)
        
        # Tendência: close atual vs 20 velas atrás (ou 1ª)
        current_close = closes[-1]
        first_close = closes[0]
        self.data['trend'] = 'ALTA' if current_close > first_close else 'BAIXA'
        
        # Volume relativo
        current_vol = volumes[-1]
        avg_vol = statistics.mean(volumes[:-1])
        self.data['volume_ratio'] = round(current_vol / avg_vol, 2) if avg_vol > 0 else 1.0
    
    def _calculate_rsi(self, prices: list, period: int = 14) -> float:
        """Calcular RSI(14)"""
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
    
    def _fetch_funding(self):
        """Fetch current funding rate"""
        print("  → Binance funding rate...", end=" ", flush=True)
        try:
            resp = requests.get(self.APIS['binance_funding'], timeout=self.TIMEOUT)
            resp.raise_for_status()
            funding = resp.json()
            
            if funding and len(funding) > 0:
                self.data['funding_rate'] = round(float(funding[0]['fundingRate']) * 100, 4)
            
            print("✓")
        except Exception as e:
            print(f"✗ ({e})")
            self.data['funding_rate'] = 0.0
    
    def _fetch_dominance(self):
        """Fetch BTC dominance"""
        print("  → CoinGecko dominância...", end=" ", flush=True)
        try:
            resp = requests.get(self.APIS['coingecko_global'], timeout=self.TIMEOUT)
            resp.raise_for_status()
            data = resp.json()
            
            self.data['btc_dominance'] = round(data['data']['btc_dominance'], 2)
            print("✓")
        except Exception as e:
            print(f"✗ ({e})")
            self.data['btc_dominance'] = 0.0
    
    def _fetch_fear_greed(self):
        """Fetch Fear & Greed Index"""
        print("  → Fear & Greed Index...", end=" ", flush=True)
        try:
            resp = requests.get(self.APIS['fear_greed'], timeout=self.TIMEOUT)
            resp.raise_for_status()
            data = resp.json()
            
            if data['data'] and len(data['data']) > 0:
                self.data['fear_greed'] = int(data['data'][0]['value'])
            
            print("✓")
        except Exception as e:
            print(f"✗ ({e})")
            self.data['fear_greed'] = 50
    
    def generate_analysis(self) -> Dict[str, Any]:
        """Gerar análise Bull/Bear/Decisão"""
        print("\n[*] Gerando análise...")
        
        analysis = {
            'timestamp': datetime.utcnow().isoformat(),
            'price': self.data['price'],
            'rsi': self.data['rsi'],
            'bull_case': self._generate_bull_case(),
            'bear_case': self._generate_bear_case(),
            'decision': self._generate_decision()
        }
        
        return analysis
    
    def _generate_bull_case(self) -> Dict[str, Any]:
        """Bull case com argumento + alvo"""
        rsi = self.data['rsi']
        price = self.data['price']
        support = self.data['support']
        funding = self.data['funding_rate']
        
        # Lógica: RSI baixo + suporte próximo + funding negativo = COMPRA
        if rsi < 40:
            argument = f"RSI está em {rsi} (oversold). Historicamente, reversão de alta é comum aqui."
            if funding < 0:
                argument += f" Funding negativo ({funding}%) reforça pressão de compra."
            target = round(price * 1.05, 0)  # +5% target
            confidence = 70 if rsi < 30 else 60
        else:
            argument = f"Preço em consolidação ({price}). Suporte em ${support:.0f} oferece entrada."
            target = round(price * 1.03, 0)  # +3% target
            confidence = 50
        
        return {
            'argument': argument,
            'target': target,
            'confidence': confidence
        }
    
    def _generate_bear_case(self) -> Dict[str, Any]:
        """Bear case com risco + alvo"""
        rsi = self.data['rsi']
        price = self.data['price']
        resistance = self.data['resistance']
        funding = self.data['funding_rate']
        
        # Lógica: RSI alto + resistência próxima + funding positivo = VENDA
        if rsi > 70:
            argument = f"RSI está em {rsi} (overbought). Risco de correção iminente."
            if funding > 0.01:
                argument += f" Funding positivo ({funding}%) sinaliza pressão de venda."
            target = round(price * 0.95, 0)  # -5% alvo
            risk = 70 if rsi > 80 else 60
        else:
            argument = f"Resistência em ${resistance:.0f} pode conter o upside."
            target = round(price * 0.97, 0)  # -3% alvo
            risk = 40
        
        return {
            'argument': argument,
            'target': target,
            'risk': risk
        }
    
    def _generate_decision(self) -> Dict[str, Any]:
        """Decisão: COMPRAR / AGUARDAR / EVITAR"""
        rsi = self.data['rsi']
        fear_greed = self.data['fear_greed']
        funding = self.data['funding_rate']
        trend = self.data['trend']
        
        # Lógica de decisão
        if rsi < 35 and fear_greed < 30:
            decision = 'COMPRAR'
            confidence = 75
            rationale = f"Oversold extremo (RSI {rsi}, F&G {fear_greed}). Setup de reversão clara."
        elif rsi > 75 and fear_greed > 70:
            decision = 'EVITAR'
            confidence = 70
            rationale = f"Overbought extremo (RSI {rsi}, F&G {fear_greed}). Aguarde correção."
        elif rsi > 60 or (funding > 0.02 and trend == 'ALTA'):
            decision = 'AGUARDAR'
            confidence = 60
            rationale = "Preço em alerta de overbought. Esperar pullback para melhor entrada."
        elif rsi < 45 and trend == 'BAIXA':
            decision = 'AGUARDAR'
            confidence = 55
            rationale = "Tendência baixa. Consolidação antes de novo impulso."
        else:
            decision = 'AGUARDAR'
            confidence = 50
            rationale = "Contexto equilibrado. Aguardar confirmação de direção."
        
        return {
            'decision': decision,
            'confidence': confidence,
            'rationale': rationale
        }
    
    def format_message(self, analysis: Dict[str, Any]) -> str:
        """Formatar mensagem para Telegram/WhatsApp"""
        now = datetime.now()
        price = analysis['price']
        rsi = analysis['rsi']
        change_24h = self.data['change_24h']
        fear_greed = self.data['fear_greed']
        btc_dom = self.data['btc_dominance']
        funding = self.data['funding_rate']
        
        # Fear & Greed label
        if fear_greed < 25:
            fg_label = "🔴 Pânico extremo"
        elif fear_greed < 45:
            fg_label = "🟠 Medo"
        elif fear_greed < 55:
            fg_label = "🟡 Neutro"
        elif fear_greed < 75:
            fg_label = "🟢 Ganância"
        else:
            fg_label = "🟢 Ganância extrema"
        
        # Trend
        trend = self.data['trend']
        support = self.data['support']
        resistance = self.data['resistance']
        volume_ratio = self.data['volume_ratio']
        
        # Montar mensagem
        msg = f"*📊 BTC — {now.strftime('%d/%m | %H:%M')} BRT*\n"
        msg += f"${price:.0f} | 24h: {change_24h:+.2f}% | {fg_label}\n"
        msg += f"Dom: {btc_dom:.1f}% | RSI: {rsi:.0f} | Funding: {funding:+.3f}%\n"
        msg += f"Tend: {trend} | Suporte: ${support:.0f} | Resist: ${resistance:.0f} | Vol: {volume_ratio}x média\n\n"
        
        # Bull Case
        bull = analysis['bull_case']
        msg += f"*🐂 Bull Case*\n"
        msg += f"{bull['argument']}\n"
        msg += f"Alvo: ${bull['target']:.0f}\n\n"
        
        # Bear Case
        bear = analysis['bear_case']
        msg += f"*🐻 Bear Case*\n"
        msg += f"{bear['argument']}\n"
        msg += f"Alvo: ${bear['target']:.0f}\n\n"
        
        # Decision
        decision = analysis['decision']
        dec_emoji = '🟢' if decision == 'COMPRAR' else ('🟡' if decision == 'AGUARDAR' else '🔴')
        msg += f"*🎯 Decisão: {dec_emoji} {decision}*\n"
        msg += f"Confiança {decision['confidence']}% | {decision['rationale']}\n"
        msg += f"⚠️ Não é conselho financeiro."
        
        return msg
    
    def save_json(self, analysis: Dict[str, Any], filepath: str):
        """Salvar análise em JSON"""
        with open(filepath, 'w') as f:
            json.dump(analysis, f, indent=2)


def main():
    """Main entry point"""
    analyzer = BTCAnalyzer()
    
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
    analyzer.save_json(analysis, '/tmp/btc_analysis.json')
    print(f"\n[✓] Análise salva em /tmp/btc_analysis.json")


if __name__ == '__main__':
    main()
