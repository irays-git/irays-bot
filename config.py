import os
from dotenv import load_dotenv

# Charger les variables du fichier .env
load_dotenv()

# Paramètres API
PAGE_ACCESS_TOKEN = os.getenv("PAGE_ACCESS_TOKEN")
PAGE_ID = os.getenv("PAGE_ID")
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN")
CLAUDE_API_KEY = os.getenv("CLAUDE_API_KEY")

# Paramètres Serveur
# On définit 5000 par défaut si rien n'est précisé dans le .env
PORT = int(os.getenv("PORT", 5000))