#!/usr/bin/env python3
"""
Ticker Validator — Valida tickers de criptomoedas em tempo real
Consulta APIs públicas para verificar se o ticker existe e é válido
"""

import requests
import json
from typing import Dict, Tuple, List

class TickerValidator:
    """Valida tickers de criptomoedas contra múltiplas APIs"""
    
    # Cache local de tickers conhecidos (para fallback)
    KNOWN_ASSETS = {
        'BTC': {'name': 'Bitcoin', 'symbol': 'BTC', 'coingecko': 'bitcoin'},
        'ETH': {'name': 'Ethereum', 'symbol': 'ETH', 'coingecko': 'ethereum'},
        'SOL': {'name': 'Solana', 'symbol': 'SOL', 'coingecko': 'solana'},
        'XRP': {'name': 'Ripple', 'symbol': 'XRP', 'coingecko': 'ripple'},
        'ADA': {'name': 'Cardano', 'symbol': 'ADA', 'coingecko': 'cardano'},
        'DOGE': {'name': 'Dogecoin', 'symbol': 'DOGE', 'coingecko': 'dogecoin'},
        'DOT': {'name': 'Polkadot', 'symbol': 'DOT', 'coingecko': 'polkadot'},
        'AVAX': {'name': 'Avalanche', 'symbol': 'AVAX', 'coingecko': 'avalanche-2'},
        'LINK': {'name': 'Chainlink', 'symbol': 'LINK', 'coingecko': 'chainlink'},
        'MATIC': {'name': 'Polygon', 'symbol': 'MATIC', 'coingecko': 'matic-network'},
        'LTC': {'name': 'Litecoin', 'symbol': 'LTC', 'coingecko': 'litecoin'},
        'BCH': {'name': 'Bitcoin Cash', 'symbol': 'BCH', 'coingecko': 'bitcoin-cash'},
        'XLM': {'name': 'Stellar', 'symbol': 'XLM', 'coingecko': 'stellar'},
        'ATOM': {'name': 'Cosmos', 'symbol': 'ATOM', 'coingecko': 'cosmos'},
        'NEAR': {'name': 'Near Protocol', 'symbol': 'NEAR', 'coingecko': 'near'},
    }
    
    TIMEOUT = 5
    RETRY_ATTEMPTS = 2
    
    def __init__(self):
        self.validated_cache = {}
    
    def validate_ticker(self, ticker: str) -> Tuple[bool, str, Dict]:
        """
        Valida um ticker contra APIs públicas
        
        Returns:
            (is_valid: bool, message: str, data: Dict with asset info)
        """
        ticker = ticker.upper().strip()
        
        # Check cache primeiro
        if ticker in self.validated_cache:
            return self.validated_cache[ticker]
        
        # Check cache local
        if ticker in self.KNOWN_ASSETS:
            result = (True, f"✓ {ticker} validado (banco local)", self.KNOWN_ASSETS[ticker])
            self.validated_cache[ticker] = result
            return result
        
        # Tentar validar contra CoinGecko
        result = self._validate_coingecko(ticker)
        if result[0]:
            self.validated_cache[ticker] = result
            return result
        
        # Tentar validar contra Binance
        result = self._validate_binance(ticker)
        if result[0]:
            self.validated_cache[ticker] = result
            return result
        
        # Nenhuma validação funcionou
        error_msg = f"❌ Ticker '{ticker}' não encontrado em CoinGecko nem em Binance"
        result = (False, error_msg, {})
        self.validated_cache[ticker] = result
        return result
    
    def _validate_coingecko(self, ticker: str) -> Tuple[bool, str, Dict]:
        """Valida contra CoinGecko API"""
        try:
            # Buscar lista de todas as criptomoedas
            url = 'https://api.coingecko.com/api/v3/coins/list'
            resp = requests.get(url, timeout=self.TIMEOUT)
            resp.raise_for_status()
            coins = resp.json()
            
            # Procurar por ticker
            for coin in coins:
                if coin['symbol'].upper() == ticker.upper():
                    # Encontrado! Buscar detalhes
                    try:
                        details_url = f"https://api.coingecko.com/api/v3/coins/{coin['id']}"
                        details = requests.get(details_url, timeout=self.TIMEOUT).json()
                        
                        data = {
                            'name': coin['name'],
                            'symbol': coin['symbol'].upper(),
                            'coingecko': coin['id'],
                            'price_usd': details.get('market_data', {}).get('current_price', {}).get('usd'),
                            'market_cap': details.get('market_data', {}).get('market_cap', {}).get('usd')
                        }
                        
                        msg = f"✓ {coin['symbol'].upper()} - {coin['name']} validado (CoinGecko)"
                        return (True, msg, data)
                    except:
                        pass
            
            return (False, f"Ticker '{ticker}' não encontrado em CoinGecko", {})
        
        except Exception as e:
            return (False, f"Erro ao consultar CoinGecko: {e}", {})
    
    def _validate_binance(self, ticker: str) -> Tuple[bool, str, Dict]:
        """Valida contra Binance API"""
        try:
            # Verificar se existe par USDT na Binance Futures
            symbol = f"{ticker.upper()}USDT"
            url = f'https://fapi.binance.com/fapi/v1/ticker/24hr?symbol={symbol}'
            resp = requests.get(url, timeout=self.TIMEOUT)
            
            if resp.status_code == 200:
                data = resp.json()
                
                asset_info = {
                    'name': ticker.upper(),
                    'symbol': ticker.upper(),
                    'binance_pair': symbol,
                    'price_usdt': float(data.get('lastPrice', 0)),
                    'change_24h': float(data.get('priceChangePercent', 0))
                }
                
                msg = f"✓ {symbol} validado (Binance Futures)"
                return (True, msg, asset_info)
            
            return (False, f"{symbol} não encontrado em Binance", {})
        
        except Exception as e:
            return (False, f"Erro ao consultar Binance: {e}", {})
    
    def get_asset_details(self, ticker: str) -> Dict:
        """Retorna detalhes do ativo após validação"""
        is_valid, msg, data = self.validate_ticker(ticker)
        
        if is_valid:
            return data
        else:
            raise ValueError(f"Ticker inválido: {msg}")
    
    def suggest_similar_tickers(self, ticker: str, limit: int = 5) -> List[str]:
        """Sugere tickers similares (fuzzy match)"""
        import difflib
        
        matches = difflib.get_close_matches(
            ticker.upper(),
            list(self.KNOWN_ASSETS.keys()),
            n=limit,
            cutoff=0.6
        )
        
        return matches


class InteractiveTickerInput:
    """Input interativo com validação de ticker"""
    
    def __init__(self):
        self.validator = TickerValidator()
    
    def input_ticker(self, position: int = 1) -> str:
        """
        Input interativo para um ticker
        Valida e repete até input válido
        
        Args:
            position: Número do ativo (1, 2 ou 3)
        
        Returns:
            Ticker validado (em UPPERCASE)
        """
        while True:
            ticker = input(f"\n📊 Ativo #{position} (exemplo: BTC, ETH, SOL) → ").strip().upper()
            
            if not ticker:
                print("⏭️  Pulando este ativo")
                return None
            
            # Validar ticker
            is_valid, message, data = self.validator.validate_ticker(ticker)
            
            if is_valid:
                print(f"✓ {message}")
                print(f"  📈 Nome: {data.get('name', ticker)}")
                if data.get('price_usdt'):
                    print(f"  💵 Preço: ${data['price_usdt']:.2f}")
                print()
                return ticker
            
            else:
                print(f"❌ {message}\n")
                
                # Sugerir similares
                suggestions = self.validator.suggest_similar_tickers(ticker)
                if suggestions:
                    print(f"💡 Você quis dizer? {', '.join(suggestions)}")
                else:
                    print("💡 Use tickers válidos (BTC, ETH, SOL, XRP, ADA, DOGE, etc)")
                
                print()
    
    def input_multiple_tickers(self, max_assets: int = 3) -> list:
        """
        Input interativo para múltiplos tickers (máx 3)
        """
        print(f"\n📊 ESCOLHA SEUS ATIVOS (máximo {max_assets})")
        print("─" * 50)
        print("Exemplos válidos: BTC, ETH, SOL, XRP, ADA, DOGE, DOT, AVAX, LINK, MATIC, LTC, BCH, etc")
        print("Digite Enter para pular um ativo\n")
        
        assets = []
        
        for i in range(1, max_assets + 1):
            ticker = self.input_ticker(position=i)
            
            if ticker:
                assets.append(ticker)
            else:
                continue
        
        if not assets:
            # Padrão: BTC
            print("⚠️  Nenhum ativo especificado. Usando BTC como padrão.")
            assets = ['BTC']
        
        return assets
    
    def validate_asset_list(self, assets: list) -> bool:
        """Valida uma lista inteira de ativos"""
        if not assets:
            return False
        
        if len(assets) > 3:
            print(f"❌ Máximo 3 ativos. Você informou {len(assets)}")
            return False
        
        for asset in assets:
            is_valid, msg, _ = self.validator.validate_ticker(asset)
            if not is_valid:
                print(f"❌ Ativo inválido: {asset}")
                return False
        
        return True


# Demo interativa
if __name__ == '__main__':
    print("\n🔍 TICKER VALIDATOR — Demo Interativa\n")
    
    validator = TickerValidator()
    
    # Teste 1: Validar único ticker
    print("1️⃣  Teste: Validar ticker único")
    is_valid, msg, data = validator.validate_ticker('BTC')
    print(f"   {msg}")
    print(f"   Data: {json.dumps(data, indent=2, default=str)}\n")
    
    # Teste 2: Ticker inválido
    print("2️⃣  Teste: Ticker inválido")
    is_valid, msg, data = validator.validate_ticker('XYZABC')
    print(f"   {msg}")
    print(f"   Sugestões: {validator.suggest_similar_tickers('XYZABC')}\n")
    
    # Teste 3: Input interativo
    print("3️⃣  Teste: Input interativo")
    ticker_input = InteractiveTickerInput()
    assets = ticker_input.input_multiple_tickers(max_assets=3)
    print(f"✓ Ativos selecionados: {', '.join(assets)}")
