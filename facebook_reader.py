import requests
import re
from config import PAGE_ACCESS_TOKEN, PAGE_ID

class FacebookReader:
    def __init__(self):
        self.token = PAGE_ACCESS_TOKEN
        self.page_id = PAGE_ID
        # On garde /feed qui est l'endpoint le plus standard testé
        self.url = f"https://graph.facebook.com/v18.0/{self.page_id}/feed"

    def get_page_summary(self):
        if not self.token: return {"name": "IRAYS", "products": []}
        
        params = {
            "access_token": self.token,
            "fields": "message,created_time",
            "limit": 10
        }
        try:
            response = requests.get(self.url, params=params, timeout=10)
            data = response.json().get('data', [])
            
            products = []
            for post in data:
                msg = post.get('message')
                if msg:
                    # Extraction des prix (Ar, MGA)
                    prices = re.findall(r'(\d+[\s\d]*?(?:Ar|MGA))', msg, re.IGNORECASE)
                    products.append({
                        "description": msg[:200],
                        "prices": prices,
                        "type": "Article"
                    })
            return {"name": "IRAYS", "products": products}
        except:
            return {"name": "IRAYS", "products": []}

facebook_reader = FacebookReader()