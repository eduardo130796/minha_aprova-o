import httpx
from app.core.config import settings

class AIProvider:
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.base_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"

    async def generate_message(self, prompt: str) -> str:
        if not self.api_key:
            return "Continue estudando com foco! Cada questão conta para sua aprovação."
            
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    f"{self.base_url}?key={self.api_key}",
                    json={
                        "contents": [{
                            "parts": [{"text": prompt}]
                        }]
                    },
                    timeout=10.0
                )
                data = response.json()
                return data['candidates'][0]['content']['parts'][0]['text']
            except Exception as e:
                print(f"AI Error: {e}")
                return "Sua evolução está sendo acompanhada. Mantenha a consistência!"
