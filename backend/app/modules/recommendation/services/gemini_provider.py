from google import genai

from app.core.config import settings


client = genai.Client(
    api_key=settings.GEMINI_API_KEY
)


class GeminiProvider:

    async def generate_insight(
        self,
        payload: dict
    ):

        prompt = f"""
Você é um coach especialista em concursos públicos.

Responda SOMENTE JSON válido.

Formato:

{{
  "message": "...",
  "strategy": "...",
  "motivation": "..."
}}

Dados:

{payload}
"""

        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt
        )

        return response.text