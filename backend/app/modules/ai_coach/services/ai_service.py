from app.infrastructure.ai.provider import AIProvider

class AICoachService:
    def __init__(self):
        self.provider = AIProvider()

    async def get_motivational_message(self, user_context: dict):
        prompt = f"""
        Você é um coach de concursos altamente motivador e estratégico.
        O usuário tem o seguinte contexto:
        - Streak: {user_context.get('streak')} dias
        - Progresso do Edital: {user_context.get('progress')}%
        - Tópico Crítico: {user_context.get('critical_topic')}
        
        Gere uma mensagem curta (máximo 280 caracteres), impactante e humana para o dashboard.
        Use um tom premium e encorajador.
        Fale diretamente com o 'Futuro Aprovado'.
        """
        return await self.provider.generate_message(prompt)

    async def get_strategic_insight(self, study_pattern: dict):
        prompt = f"""
        Analise este padrão de estudo: {study_pattern}
        Gere um insight estratégico curto para o dashboard que ajude na aprovação.
        Exemplo: 'Você costuma errar Crase à noite, tente estudar pela manhã'.
        Seja direto e profissional.
        """
        return await self.provider.generate_message(prompt)
