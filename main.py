import os
from flask import Flask, request
from messenger_bot import messenger_bot
from claude_handler import claude_handler
from config import VERIFY_TOKEN

app = Flask(__name__)

@app.route("/", methods=['GET', 'POST', 'HEAD'])
def webhook():
    # 1. Gestion du test de Render (HEAD)
    if request.method == 'HEAD':
        return "OK", 200

    # 2. Vérification du Webhook par Facebook (GET)
    if request.method == 'GET':
        mode = request.args.get("hub.mode")
        token = request.args.get("hub.verify_token")
        challenge = request.args.get("hub.challenge")

        if mode == "subscribe" and token == VERIFY_TOKEN:
            print("WEBHOOK_VERIFIED")
            return challenge, 200
        return "Verification failed", 403

    # 3. Réception des messages (POST)
    if request.method == 'POST':
        data = request.get_json()
        
        if data and data.get("object") == "page":
            for entry in data["entry"]:
                for messaging_event in entry.get("messaging", []):
                    if messaging_event.get("message"):
                        sender_id = messaging_event["sender"]["id"]
                        
                        if messaging_event["message"].get("is_echo"):
                            continue
                            
                        message_text = messaging_event["message"].get("text")
                        
                        if message_text:
                            print(f"📩 Message reçu : {message_text}")
                            try:
                                # On récupère la réponse de Claude
                                reponse_ia = claude_handler.get_response(message_text)
                                # On envoie via messenger_bot
                                messenger_bot.send_message(sender_id, reponse_ia)
                            except Exception as e:
                                print(f"Erreur IA/Envoi : {e}")

        # Toujours renvoyer 200 à Facebook pour confirmer la réception
        return "EVENT_RECEIVED", 200

    # Fallback pour toute autre méthode
    return "OK", 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)
