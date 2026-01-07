import requests
import json
from datetime import datetime

class TelegramNotifier:
    def __init__(self, token="", chat_id=""):
        self.token = token
        self.chat_id = chat_id
        self.base_url = f"https://api.telegram.org/bot{token}"
    
    def set_credentials(self, token, chat_id):
        """Imposta le credenziali Telegram"""
        self.token = token
        self.chat_id = chat_id
        self.base_url = f"https://api.telegram.org/bot{token}"
    
    def send_message(self, message, parse_mode="Markdown", reply_markup=None):
        """Invia un messaggio a Telegram, con supporto per bottoni inline."""
        try:
            url = f"{self.base_url}/sendMessage"
            
            data = {
                "chat_id": self.chat_id,
                "text": message,
                "parse_mode": parse_mode
            }
            if reply_markup:
                data["reply_markup"] = json.dumps(reply_markup)
            
            response = requests.post(url, data=data)
            
            if response.status_code == 200:
                return {"success": True, "message": "Messaggio inviato con successo"}
            else:
                return {"success": False, "error": f"Errore HTTP: {response.status_code}", "response": response.text}
                
        except Exception as e:
            return {"success": False, "error": f"Errore di connessione: {str(e)}"}
    
    def send_discord_notification(self, message):
        """Invia notifica specifica per messaggi Discord"""
        try:
            telegram_message = f"""
🔔 **Nuovo messaggio Discord**
📱 Rilevato: {datetime.now().strftime('%H:%M:%S')}
📝 Contenuto:
{message}
"""
            
            return self.send_message(telegram_message)
            
        except Exception as e:
            return {"success": False, "error": f"Errore nella formattazione del messaggio: {str(e)}"}
    
    def send_trade_notification(self, trade_data, action="Nuovo trade rilevato"):
        """Invia notifica specifica per trade con un bottone 'Enter Trade'."""
        try:
            telegram_message = f"""
🚀 **{action}**
📊 Token: {trade_data.token_name}
💰 Entry Price: {trade_data.entry_price}
📈 Side: {trade_data.side}
🛑 Stop Loss: {trade_data.stop_loss}
🎯 Take Profit: {trade_data.take_profit}
⏰ Rilevato: {datetime.now().strftime('%H:%M:%S')}
"""
            # NOTA: La quantità (qty) non è in trade_data, uso '0.01' come default.
            # Dovrà essere gestita o resa configurabile.
            side_bybit = "Buy" if trade_data.side.lower() == 'long' else "Sell"
            symbol_bybit = trade_data.token_name.replace('/', '')
            qty = trade_data.bought_token_amount
            
            callback_data = f"enter_trade:{symbol_bybit}:{side_bybit}:{qty}:{trade_data.entry_price}"

            keyboard = {
                "inline_keyboard": [
                    [
                        {"text": "Enter Trade", "callback_data": callback_data}
                    ]
                ]
            }
            
            return self.send_message(telegram_message, reply_markup=keyboard)
            
        except Exception as e:
            return {"success": False, "error": f"Errore nella formattazione del trade: {str(e)}"}
    
    def send_error_notification(self, error_message):
        """Invia notifica di errore"""
        try:
            telegram_message = f"""
❌ **Errore Sistema**
⚠️ Messaggio: {error_message}
⏰ Timestamp: {datetime.now().strftime('%H:%M:%S')}
"""
            
            return self.send_message(telegram_message)
            
        except Exception as e:
            return {"success": False, "error": f"Errore nell'invio notifica errore: {str(e)}"}
    
    def test_connection(self):
        """Testa la connessione con Telegram"""
        try:
            url = f"{self.base_url}/getMe"
            response = requests.get(url)
            
            if response.status_code == 200:
                bot_info = response.json()
                return {"success": True, "bot_name": bot_info['result']['first_name']}
            else:
                return {"success": False, "error": f"Errore API: {response.status_code}"}
                
        except Exception as e:
            return {"success": False, "error": f"Errore di connessione: {str(e)}"} 