import requests
from config import PAGE_ACCESS_TOKEN

class MessengerBot:
    def __init__(self):
        self.token = PAGE_ACCESS_TOKEN
        self.graph_url = "https://graph.facebook.com/v18.0/me/messages"

    def send_message(self, recipient_id, message_text):
        params = {"access_token": self.token}
        data = {
            "messaging_type": "RESPONSE",
            "recipient": {"id": recipient_id},
            "message": {"text": message_text}
        }
        try:
            r = requests.post(self.graph_url, params=params, json=data)
            return r.status_code == 200
        except:
            return False

    def get_sender_name(self, sender_id):
        # Paramètre validé pour récupérer le prénom du client
        url = f"https://graph.facebook.com/v18.0/{sender_id}"
        params = {"access_token": self.token, "fields": "first_name"}
        try:
            return requests.get(url, params=params).json().get('first_name', 'Client')
        except:
            return "Client"

messenger_bot = MessengerBot()