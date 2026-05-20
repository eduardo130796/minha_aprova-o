import asyncio
from typing import List, Optional
from app.infrastructure.ai.base import BaseAIProvider
from app.infrastructure.ai.gemini import GeminiProvider

class CoachAIService:
    def __init__(self, providers: Optional[List[BaseAIProvider]] = None):
        self.providers = providers or [GeminiProvider()]
        
    async def generate_response(self, prompt: str, system_instruction: str = None) -> str:
        for provider in self.providers:
            try:
                # Basic retry logic
                for attempt in range(2):
                    try:
                        return await provider.generate(prompt, system_instruction)
                    except Exception:
                        if attempt == 1: raise
                        await asyncio.sleep(1)
            except Exception as e:
                print(f"[CoachAIService] Provider {provider.get_name()} failed: {e}")
                continue
                
        return "Continue firme nos estudos! A constância é o segredo da aprovação."

    async def get_study_motivation(self, context: dict) -> str:
        system = """
        Você é o 'Coach Minha Aprovação', um mentor de elite para concursos públicos.
        Seu tom é motivador, estratégico, direto e premium. 
        Você nunca é genérico. Use os dados do usuário para ser específico.
        """
        
        prompt = f"""
        Contexto do Usuário:
        - Streak: {context.get('streak')} dias
        - Progresso Geral: {context.get('progress')}%
        - Riscos: {context.get('risks_count')} ativos
        - Tópico do Dia: {context.get('focus_topic')}
        
        Gere uma mensagem curta de incentivo estratégico (máx 200 caracteres).
        """
        
        return await self.generate_response(prompt, system)
