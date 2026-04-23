import os
from flask import Flask, request
from messenger_bot import messenger_bot
from claude_handler import claude_handler
from config import VERIFY_TOKEN

app = Flask(__name__)

@app.route("/", methods=['GET'])
def verify():
    # Vérification du Webhook par Facebook
    if request.args.get("hub.mode") == "subscribe" and request.args.get("hub.challenge"):
        if not request.args.get("hub.verify_token") == VERIFY_TOKEN:
            return "Verification token mismatch", 403
        return request.args.get("hub.challenge"), 200
    return "Hello World", 200

@app.route("/", methods=['POST'])
def webhook():
    data = request.get_json()
    
    if data["object"] == "page":
        for entry in data["entry"]:
            for messaging_event in entry["messaging"]:
                if messaging_event.get("message"):
                    sender_id = messaging_event["sender"]["id"]
                    
                    # On ignore si c'est un message envoyé par le bot lui-même
                    if messaging_event["message"].get("is_echo"):
                        continue
                        
                    message_text = messaging_event["message"].get("text")
                    
                    if message_text:
                        print(f"📩 Message reçu de {sender_id} : {message_text}")
                        
                        # --- LA PARTIE MAGIQUE ---
                        # 1. On demande à l'IA (Claude) quoi répondre
                        reponse_ia = claude_handler.get_response(message_text)
                        
                        # 2. On envoie la réponse de l'IA au client sur Messenger
                        messenger_bot.send_message(sender_id, reponse_ia)
                        # -------------------------

    return "ok", 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
