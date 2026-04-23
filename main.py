from flask import Flask, request
from config import PORT, VERIFY_TOKEN
from messenger_bot import messenger_bot

app = Flask(__name__)

@app.route("/", methods=['GET', 'POST'])
def webhook():
    # Vérification du Webhook par Facebook
    if request.method == 'GET':
        mode = request.args.get('hub.mode')
        token = request.args.get('hub.verify_token')
        challenge = request.args.get('hub.challenge')

        if mode == 'subscribe' and token == VERIFY_TOKEN:
            print("✅ Webhook validé !")
            return challenge, 200
        return "Erreur de token", 403

    # Réception des messages
    if request.method == 'POST':
        data = request.get_json()
        if data.get("object") == "page":
            for entry in data.get("entry", []):
                for messaging_event in entry.get("messaging", []):
                    # On traite uniquement les messages texte entrants
                    if messaging_event.get('message') and not messaging_event['message'].get('is_echo'):
                        sender_id = messaging_event['sender']['id']
                        message_text = messaging_event['message'].get('text', '')
                        
                        print(f"📩 Message reçu de {sender_id} : {message_text}")
                        
                        # Appel du bot pour répondre
                        messenger_bot.send_message(sender_id, "Bonjour ! Je traite votre message...")
            
            return "EVENT_RECEIVED", 200
    return "Non trouvé", 404

if __name__ == "__main__":
    print(f"🚀 Serveur IRAYIS lancé sur le port {PORT}")
    app.run(host='0.0.0.0', port=PORT)
