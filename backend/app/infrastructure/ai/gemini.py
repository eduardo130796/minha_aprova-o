import httpx
from .base import BaseAIProvider
from app.core.config import settings

class GeminiProvider(BaseAIProvider):
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.model = "gemini-1.5-flash"
        self.base_url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"

    def get_name(self) -> str:
        return "gemini"

    async def generate(self, prompt: str, system_instruction: str = None) -> str:
        if not self.api_key:
            return "Mantenha o foco! Cada questão te deixa mais perto da aprovação."

        async with httpx.AsyncClient() as client:
            try:
                payload = {
                    "contents": [{"parts": [{"text": prompt}]}]
                }
                if system_instruction:
                    payload["system_instruction"] = {"parts": [{"text": system_instruction}]}

                response = await client.post(
                    f"{self.base_url}?key={self.api_key}",
                    json=payload,
                    timeout=15.0
                )
                response.raise_for_status()
                data = response.json()
                return data['candidates'][0]['content']['parts'][0]['text']
            except Exception as e:
                print(f"[AI] Gemini Error: {e}")
                return "Sua jornada é única. Continue evoluindo!"
