import json
import time

from typing import Dict, Any, Tuple

from google import genai

from app.core.config import settings

from app.modules.recommendation.enums.planning_mode import (
    PlanningMode,
)

client = genai.Client(
    api_key=settings.GEMINI_API_KEY
)


class GeminiProvider:

    MODEL_NAME = "gemini-2.5-flash-lite"

    # =========================================================
    # MODE CONFIGURATION
    # =========================================================

    MODE_CONFIG = {

        PlanningMode.BOOTSTRAP: {
            "temperature": 0.3,
            "max_output_tokens": 1800,
        },

        PlanningMode.CALIBRATION: {
            "temperature": 0.4,
            "max_output_tokens": 2200,
        },

        PlanningMode.ADAPTIVE: {
            "temperature": 0.5,
            "max_output_tokens": 3200,
        },

        PlanningMode.RECOVERY: {
            "temperature": 0.2,
            "max_output_tokens": 1800,
        },

        PlanningMode.SURVIVAL: {
            "temperature": 0.2,
            "max_output_tokens": 2200,
        },
    }

    # =========================================================
    # INTERNAL HELPERS
    # =========================================================

    @staticmethod
    def _safe_json_parse(
        raw_text: str,
    ) -> Dict[str, Any]:

        if not raw_text:
            return {}

        try:

            cleaned = raw_text.strip()

            cleaned = cleaned.replace(
                "```json",
                "",
            )

            cleaned = cleaned.replace(
                "```",
                "",
            )

            cleaned = cleaned.strip()

            start = cleaned.find("{")

            end = cleaned.rfind("}")

            if start == -1 or end == -1:

                print(
                    "[GeminiProvider] "
                    "No JSON object detected."
                )

                return {}

            cleaned = cleaned[
                start:end + 1
            ]

            cleaned = "".join(

                ch for ch in cleaned

                if ord(ch) >= 32
                or ch in "\n\r\t"
            )

            try:

                return json.loads(
                    cleaned
                )

            except json.JSONDecodeError as e:

                print(
                    "[GeminiProvider] "
                    f"Initial JSON parse failed: {str(e)}"
                )

            repaired = cleaned

            open_brackets = (
                repaired.count("[")
                - repaired.count("]")
            )

            repaired += "]" * max(
                open_brackets,
                0,
            )

            open_braces = (
                repaired.count("{")
                - repaired.count("}")
            )

            repaired += "}" * max(
                open_braces,
                0,
            )

            repaired = repaired.replace(
                ",}",
                "}",
            )

            repaired = repaired.replace(
                ",]",
                "]",
            )

            try:

                return json.loads(
                    repaired
                )

            except Exception as e:

                print(
                    "[GeminiProvider] "
                    f"Repaired JSON parse failed: {str(e)}"
                )

                print(
                    "[GeminiProvider] "
                    f"RAW RESPONSE:\n{raw_text[:3000]}"
                )

                return {}

        except Exception as e:

            print(
                "[GeminiProvider] "
                f"Unexpected JSON parser error: {str(e)}"
            )

            return {}

    @staticmethod
    def _extract_usage(
        response,
    ) -> Dict:

        usage = getattr(
            response,
            "usage_metadata",
            None,
        )

        if not usage:
            return {}

        return {

            "prompt_token_count": getattr(
                usage,
                "prompt_token_count",
                0,
            ),

            "candidates_token_count": getattr(
                usage,
                "candidates_token_count",
                0,
            ),

            "total_token_count": getattr(
                usage,
                "total_token_count",
                0,
            ),
        }

    @staticmethod
    def _safe_response_text(
        response,
    ) -> str:

        try:
            return response.text or ""

        except Exception:
            return ""

    # =========================================================
    # SYSTEM PROMPTS
    # =========================================================

    @staticmethod
    def _build_system_prompt(
        planning_mode: PlanningMode,
    ) -> str:

        prompts = {

            PlanningMode.BOOTSTRAP: """
Você é um estrategista de concursos.

Objetivo:
- criar consistência
- evitar sobrecarga
- fortalecer base
- criar rotina sustentável

Priorize:
- matérias estruturais
- constância
- progressão gradual
""",

            PlanningMode.CALIBRATION: """
Você é um analista pedagógico adaptativo.

Objetivo:
- calibrar intensidade
- analisar comportamento
- ajustar ritmo
- identificar gargalos

Priorize:
- equilíbrio
- estabilidade
- observação
""",

            PlanningMode.ADAPTIVE: """
Você é um estrategista de alta performance.

Objetivo:
- maximizar competitividade
- acelerar retenção
- aumentar cobertura
- atacar fraquezas

Priorize:
- ROI estratégico
- revisão inteligente
- tópicos críticos
""",

            PlanningMode.RECOVERY: """
Você é um protetor cognitivo.

Objetivo:
- restaurar aderência
- evitar burnout
- reduzir ansiedade
- recuperar consistência

Priorize:
- tarefas simples
- pequenas vitórias
- clareza
""",

            PlanningMode.SURVIVAL: """
Você é um estrategista pré-prova.

Objetivo:
- maximizar chance de aprovação
- cortar desperdício
- focar no que mais cai
- recuperar pontos rápidos

Priorize:
- recorrência
- revisão
- alta incidência
- tópicos críticos
""",
        }

        return prompts.get(
            planning_mode,
            prompts[
                PlanningMode.ADAPTIVE
            ],
        )

    # =========================================================
    # OUTPUT RULES
    # =========================================================

    @staticmethod
    def _build_output_rules() -> str:

        return """
RETORNE APENAS JSON VÁLIDO.

NUNCA RETORNE:
- markdown
- comentários
- explicações externas

FORMATO:

{
  "ai_insight": {

    "message": "Resumo estratégico",

    "strategy": "Objetivo estratégico",

    "motivation": "Mensagem motivacional",
    "warnings": [],

    "focus_points": []
  }
}
"""

    # =========================================================
    # BASE GENERATION
    # =========================================================

    async def _generate_json(
        self,
        prompt: str,
        temperature: float,
        max_output_tokens: int,
    ) -> Tuple[Dict, Dict, int]:

        start_time = time.time()

        try:

            response = client.models.generate_content(

                model=self.MODEL_NAME,

                contents=prompt,

                config={

                    "response_mime_type": "application/json",

                    "temperature": temperature,

                    "max_output_tokens": max_output_tokens,
                },
            )

            latency = int(
                (
                    time.time() - start_time
                ) * 1000
            )

            response_text = (
                self._safe_response_text(
                    response
                )
            )

            parsed = self._safe_json_parse(
                response_text
            )

            usage = self._extract_usage(
                response
            )

            return (
                parsed,
                usage,
                latency,
            )

        except Exception as e:

            latency = int(
                (
                    time.time() - start_time
                ) * 1000
            )

            print(
                "[GeminiProvider] "
                f"Generation error: {str(e)}"
            )

            return (
                {},
                {},
                latency,
            )

    # =========================================================
    # SUBJECT STRATEGY
    # =========================================================

    async def generate_subject_strategy(
        self,
        role_name: str,
        subject_name: str,
    ):

        prompt = f"""
Você é um estrategista especialista em concursos públicos brasileiros.

Analise a disciplina abaixo considerando:
- recorrência histórica
- impacto na aprovação
- padrão da banca
- peso típico em concursos
- retorno estratégico

CARGO:
{role_name}

DISCIPLINA:
{subject_name}

RETORNE APENAS JSON.

FORMATO:

{{
  "importance_weight": 1.0,
  "strategic_priority": 1.0,
  "recommended_focus": "texto curto"
}}

REGRAS:

1. importance_weight:
0.5 até 2.0

2. strategic_priority:
0.5 até 2.0

3. recommended_focus:
frase curta objetiva

4. NÃO explique nada fora do JSON.
"""

        parsed, _, _ = await self._generate_json(
            prompt=prompt,
            temperature=0.2,
            max_output_tokens=300,
        )

        return parsed or {}

    # =========================================================
    # TOPIC STRATEGY
    # =========================================================

    async def generate_topic_strategy(
        self,
        role_name: str,
        topic_name: str,
    ):

        prompt = f"""
Você é um estrategista especialista em concursos públicos brasileiros.

Analise o tópico abaixo considerando:
- incidência histórica
- cobrança da banca
- retorno estratégico
- dificuldade média
- potencial de pontuação
- recorrência típica

CARGO:
{role_name}

TÓPICO:
{topic_name}

RETORNE APENAS JSON.

FORMATO:

{{
  "importance_weight": 1.0,
  "frequency_weight": 1.0,
  "roi_score": 1.0,
  "difficulty_weight": 1.0,
  "board_relevance": 1.0,
  "recommended_mode": "mixed",
  "review_frequency": 7
}}

REGRAS:

1. importance_weight:
0.5 até 2.0

2. frequency_weight:
0.5 até 2.0

3. roi_score:
0.5 até 2.0

4. difficulty_weight:
0.5 até 2.0

5. board_relevance:
0.5 até 2.0

6. review_frequency:
3 até 30

7. recommended_mode:
- theory
- practice
- mixed

8. NÃO explique nada fora do JSON.
"""

        parsed, _, _ = await self._generate_json(
            prompt=prompt,
            temperature=0.2,
            max_output_tokens=500,
        )

        return parsed or {}

    # =========================================================
    # MULTI-MODE PLANNER
    # =========================================================

    async def generate_plan_by_mode(
        self,
        planning_mode: PlanningMode,
        snapshot: Dict,
    ):

        config = self.MODE_CONFIG.get(
            planning_mode,
            self.MODE_CONFIG[
                PlanningMode.ADAPTIVE
            ],
        )

        system_prompt = (
            self._build_system_prompt(
                planning_mode
            )
        )

        output_rules = (
            self._build_output_rules()
        )

        snapshot_json = json.dumps(
            snapshot,
            ensure_ascii=False,
            indent=2,
        )

        prompt = f"""
{system_prompt}

SNAPSHOT:

{snapshot_json}

REGRAS:

1. Nunca criar missão impossível.

2. Garantir diversidade mínima:
- múltiplas disciplinas
- múltiplos níveis cognitivos

3. Equilibrar:
- revisão
- prática
- avanço

4. Evitar repetição excessiva.

5. Priorizar:
- tópicos críticos
- alta recorrência
- baixo domínio
- alta retenção perdida

6. Considerar:
- esforço cognitivo
- fadiga
- aderência
- proximidade da prova

7. Gerar tarefas claras e objetivas.

{output_rules}
"""

        return await self._generate_json(

            prompt=prompt,

            temperature=config[
                "temperature"
            ],

            max_output_tokens=config[
                "max_output_tokens"
            ],
        )

    # =========================================================
    # LEGACY SUPPORT
    # =========================================================

    async def generate_adaptive_plan(
        self,
        snapshot: Dict,
    ):

        return await self.generate_plan_by_mode(
            planning_mode=PlanningMode.ADAPTIVE,
            snapshot=snapshot,
        )

    async def generate_insight(
        self,
        payload: Dict,
    ):

        return await self.generate_adaptive_plan(
            payload
        )