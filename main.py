@app.route("/", methods=['GET', 'POST'])
def webhook():
    if request.method == 'GET':
        # Cette partie sert à la vérification de Facebook (ne pas toucher)
        if request.args.get("hub.mode") == "subscribe":
            return request.args.get("hub.challenge")
        return "Hello World", 200

    if request.method == 'POST':
        print("--- SIGNAL REÇU DE FACEBOOK ---") # <--- AJOUTE ÇA
        data = request.get_json()
        print(f"Contenu : {data}") # <--- AJOUTE ÇA AUSSI
        
        # Le reste de ton code...
        if data.get("object") == "page":
            # ... ton traitement ...
            return "EVENT_RECEIVED", 200
    
    return "ok", 200
