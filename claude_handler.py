# claude_handler.py
import requests
import json
import os
import re
from config import CLAUDE_API_KEY
# Assure-toi que facebook_reader est bien présent dans ton dossier
try:
    from facebook_reader import facebook_reader
except ImportError:
    facebook_reader = None

class ClaudeHandler:
    def __init__(self):
        self.api_key = CLAUDE_API_KEY
        self.base_url = "https://openrouter.ai/api/v1/chat/completions"
        # Mise à jour vers un modèle gratuit performant
        self.model = "z-ai/glm-4.5-air:free"  
        self.conversations_file = "conversations_history.json"
        self.conversations = self.load_conversations()
        
        # Charger les infos de la page
        self.page_cache_file = "page_cache.json"
        self.page_info = self.load_or_refresh_page_info()
    
    def load_conversations(self):
        if os.path.exists(self.conversations_file):
            try:
                with open(self.conversations_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def save_conversations(self):
        try:
            # Garder les 50 dernières conversations pour éviter la saturation
            recent_convs = dict(list(self.conversations.items())[-50:])
            with open(self.conversations_file, 'w', encoding='utf-8') as f:
                json.dump(recent_convs, f, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"⚠️ Erreur sauvegarde historique: {e}")
    
    def load_or_refresh_page_info(self):
        """Charge ou rafraîchit les infos de la page"""
        try:
            if facebook_reader:
                page_data = facebook_reader.get_page_summary()
                with open(self.page_cache_file, 'w', encoding='utf-8') as f:
                    json.dump(page_data, f, ensure_ascii=False)
                return page_data
        except Exception as e:
            print(f"❌ Erreur rafraîchissement page info: {e}")
            
        if os.path.exists(self.page_cache_file):
            try:
                with open(self.page_cache_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        return {"name": "IRAYS", "about": "Vente en ligne", "followers": 0, "products": []}
    
    def detect_language(self, text):
        french_indicators = [
            'bonjour', 'salut', 'merci', 'produit', 'commande', 'prix', 'livraison',
            'disponible', 'acheter', 'combien', 'euro', '€', 'madagascar', 'malagasy',
            'article', 'promotion', 'réduction'
        ]
        
        english_indicators = [
            'hello', 'hi', 'thanks', 'product', 'order', 'price', 'shipping',
            'available', 'buy', 'how much', 'delivery', 'item',
            'promotion', 'discount'
        ]
        
        malagasy_indicators = [
            'manahoana', 'salama', 'misaotra', 'zavatra', 'fahazo', 'vidy', 
            'hirea', 'mahavita', 'oaty', 'ariary', 'ar', 'malagasy', 'madagasikara',
            'inona', 'mis', 'ao', 'afa', 'azo', 'entana', 'vidin', 'lahy', 'vavy',
            'ankizy', 'reny', 'ray', 'fahatelo', 'fahavaratra', 'fandefa'
        ]
        
        text_lower = text.lower().strip()
        
        french_score = sum(1 for word in french_indicators if word in text_lower)
        english_score = sum(1 for word in english_indicators if word in text_lower)
        malagasy_score = sum(1 for word in malagasy_indicators if word in text_lower)
        
        scores = {'fr': french_score, 'en': english_score, 'mg': malagasy_score}
        detected_lang = max(scores, key=scores.get)
        
        if max(scores.values()) < 1:
            return 'fr'
        
        return detected_lang
    
    def update_conversation_history(self, user_id, message, response, language):
        if user_id not in self.conversations:
            self.conversations[user_id] = {
                "history": [],
                "preferred_language": language,
                "first_contact": "2026-04-23"
            }
        
        self.conversations[user_id]["history"].append({
            "timestamp": "2026-04-23T07:55:00",
            "message": message,
            "response": response,
            "language": language
        })
        
        if len(self.conversations[user_id]["history"]) > 10:
            self.conversations[user_id]["history"] = self.conversations[user_id]["history"][-10:]
        
        self.conversations[user_id]["preferred_language"] = language
        self.save_conversations()
    
    def get_user_context(self, user_id):
        if user_id in self.conversations:
            history = self.conversations[user_id]["history"]
            return {
                "recent_history": history[-3:] if len(history) >= 3 else history,
                "preferred_language": self.conversations[user_id]["preferred_language"],
                "total_interactions": len(history)
            }
        return {"recent_history": [], "preferred_language": "fr", "total_interactions": 0}
    
    def build_page_context(self):
        context = f"\n=== CONTEXTE PAGE {self.page_info.get('name', 'IRAYS')} ===\n"
        context += f"Activité: {self.page_info.get('about', 'Vente en ligne')}\n"
        
        products = self.page_info.get('products', [])
        if products:
            context += f"\n_articles_en_vente_ (top 3):\n"
            sorted_products = sorted(products, key=lambda x: x.get('engagement', 0), reverse=True)[:3]
            for i, product in enumerate(sorted_products, 1):
                prices = product.get('prices', [])
                prices_str = ", ".join(prices) if prices else "Prix à confirmer"
                context += f"{i}. {product.get('description', '')[:100]}... ({prices_str})\n"
        else:
            context += "\n_aucun_article_particulier_en_vedette_\n"
        return context
    
    def build_history_context(self, user_context):
        history = user_context.get("recent_history", [])
        if not history: return ""
        
        context = "\nHistorique récent conversation:\n"
        for interaction in history[-2:]:
            context += f"- Client: {interaction['message'][:50]}...\n"
            context += f"- Réponse: {interaction['response'][:50]}...\n"
        return context
    
    def call_openrouter(self, prompt, language="fr"):
        try:
            language_instructions = {
                "fr": "Réponds en français de manière concise et professionnelle.",
                "en": "Respond in English concisely and professionally.",
                "mg": "Ampahany amin'ny teny Malagasy fohy sy ara-barotra."
            }
            
            system_prompt = f"""Tu es un assistant commercial pour IRAYS - VENTE EN LIGNE.
            {language_instructions.get(language, language_instructions["fr"])}"""
            
            response = requests.post(
                url=self.base_url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": "http://localhost",
                    "X-Title": "IRAYS Bot"
                },
                json={
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.7,
                    "max_tokens": 500
                },
                timeout=25
            )
            
            if response.status_code == 200:
                return response.json()["choices"][0]["message"]["content"].strip()
            return '{"reponse": "Merci !"}' # Fallback JSON
                
        except Exception as e:
            print(f"Erreur appel OpenRouter: {e}")
            return '{"reponse": "Merci !"}'
    
    def process_message(self, user_message, sender_name="Client", user_id=""):
        detected_language = self.detect_language(user_message)
        user_context = self.get_user_context(user_id)
        
        page_context = self.build_page_context()
        history_context = self.build_history_context(user_context)
        
        # Ton prompt original conservé
        prompt = f"""{page_context}
MESSAGE CLIENT: "{user_message}"
{history_context}
CLIENT: {sender_name}
LANGUE: {detected_language}

ANALYSE ET RÉPONSE CONCISE EN FORMAT JSON:
{{
    "analyse": {{
        "sentiment": "positif|negatif|neutre",
        "intent": "question_produit|commande|reclamation|info_generale|autre",
        "urgence": "basse|moyenne|haute"
    }},
    "reponse": "Ta réponse ici"
}}

CONSIGNES:
- Maximum 2 phrases
- Adaptée à la langue du client
- Focus sur vente en ligne"""

        response_text = self.call_openrouter(prompt, detected_language)
        
        try:
            # Nettoyage robuste du JSON (enlève les balises ```json)
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
            else:
                raise ValueError("Aucun JSON trouvé")

            if "reponse" in result:
                self.update_conversation_history(
                    user_id, user_message, result["reponse"], detected_language
                )
            return result

        except Exception as e:
            print(f"❌ Erreur parsing JSON: {e}")
            fallback = {
                "mg": "Misaotra anao! Afaka manome ny lisitry ny entana izahay.",
                "en": "Thank you! We can provide you with our product list.",
                "fr": "Merci ! Je peux vous donner la liste de nos produits."
            }.get(detected_language, "Merci !")
            
            return {
                "analyse": {"sentiment": "neutre", "intent": "info_generale", "urgence": "moyenne"},
                "reponse": fallback
            }

claude_handler = ClaudeHandler()