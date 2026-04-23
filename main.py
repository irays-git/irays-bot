import os
from flask import Flask, request
from messenger_bot import messenger_bot
from claude_handler import claude_handler
from config import VERIFY_TOKEN

# 1. ON CRÉE L'APPLICATION D'ABORD (Très important !)
app = Flask(__name__)

# 2. ENSUITE ON DÉFINIT LES ROUTES
@app.route("/", methods=['GET', 'POST'])
def webhook():
    if request.method == 'GET':
        # Vérification de Facebook
        if request.args.get("hub.mode") == "subscribe":
            return request.args.get("hub.challenge"), 200
        return "Hello World", 200

    if request.method == 'POST':
        print("--- SIGNAL REÇU DE FACEBOOK ---")
        data = request.get_json()
        
        if data.get("object") == "page":
            for entry in data["entry"]:
                for messaging_event in entry["messaging"]:
                    if messaging_event.get("message"):
                        sender_id = messaging_event["sender"]["id"]
                        message_text = messaging_event["message"].get("text")
                        
                        if message_text:
                            print(f"📩 Message de {sender_id}: {message_text}")
                            
                            # Réponse de l'IA
                            reponse_ia = claude_handler.get_response(message_text)
                            
                            # Envoi sur Messenger
                            messenger_bot.send_message(sender_id, reponse_ia)
                            
        return "ok", 200

# 3. ON LANCE LE SERVEUR À LA FIN
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)
