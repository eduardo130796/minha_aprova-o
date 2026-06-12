import re
import pdfplumber

from datetime import datetime
from typing import Dict, Any, List

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.modules.exams.models.exam_profile import (
    ExamProfile,
)



from app.modules.recommendation.services.gemini_provider import (
    GeminiProvider,
)


class EditalService:

    MAX_PAGES = 50

    MAX_CHARS = 40000

    MIN_TEXT_SIZE = 500

    # =========================================================
    # PUBLIC PIPELINE
    # =========================================================

    @staticmethod
    async def process_edital_pdf(
        db: Session,
        file_path: str,
    ) -> Dict[str, Any]:

        """
        Complete edital ingestion pipeline.

        Flow:
        PDF
        -> Extraction
        -> Cleaning
        -> AI Parse
        -> Validation
        -> Persistence
        -> Strategic Mapping
        """

        try:

            # =================================================
            # 1. PDF EXTRACTION
            # =================================================

            extracted_text = (
                EditalService._extract_pdf_text(
                    file_path
                )
            )

            if not extracted_text:

                raise Exception(
                    "Não foi possível extrair texto do PDF."
                )

            # =================================================
            # 2. CLEANING
            # =================================================

            cleaned_text = (
                EditalService._clean_text(
                    extracted_text
                )
            )

            if len(cleaned_text) < EditalService.MIN_TEXT_SIZE:

                raise Exception(
                    "O edital possui pouco texto legível."
                )

            # =================================================
            # 3. AI PARSING
            # =================================================

            provider = GeminiProvider()

            (
                parsed_data,
                usage,
                latency,
            ) = await provider.parse_edital(
                cleaned_text
            )

            print(
                "[EditalService] Parsed Data:",
                parsed_data,
            )

            # =================================================
            # 4. VALIDATION
            # =================================================

            validated_data = (
                EditalService._validate_parsed_data(
                    parsed_data
                )
            )

            # =================================================
            # 5. PERSIST EXAM
            # =================================================

            exam = (
                EditalService._persist_exam(
                    db,
                    validated_data,
                )
            )

            # =================================================
            # 6. STRATEGIC MAPPING
            # =================================================

            ExamStrategyService.create_exam_strategy(

                db=db,

                exam_id=exam.id,

                parsed_subjects=validated_data[
                    "subjects"
                ],
            )

            db.commit()

            # =================================================
            # 7. FINAL RESPONSE
            # =================================================

            return {

                "success": True,

                "exam_id": exam.id,

                "exam_name": exam.name,

                "subjects_count": len(
                    validated_data["subjects"]
                ),

                "tokens": usage.get(
                    "total_token_count",
                    0,
                ),

                "latency_ms": latency,
            }

        except SQLAlchemyError as e:

            db.rollback()

            print(
                "[EditalService] Database Error:",
                str(e),
            )

            raise Exception(
                "Erro ao salvar edital no banco."
            )

        except Exception as e:

            db.rollback()

            print(
                "[EditalService] Pipeline Error:",
                str(e),
            )

            raise Exception(str(e))

    # =========================================================
    # PDF EXTRACTION
    # =========================================================

    @staticmethod
    def _extract_pdf_text(
        file_path: str,
    ) -> str:

        text_parts = []

        try:

            with pdfplumber.open(
                file_path
            ) as pdf:

                total_pages = min(
                    len(pdf.pages),
                    EditalService.MAX_PAGES,
                )

                for i in range(total_pages):

                    try:

                        page = pdf.pages[i]

                        extracted = (
                            page.extract_text()
                        )

                        if extracted:

                            text_parts.append(
                                extracted
                            )

                    except Exception as e:

                        print(
                            "[EditalService] "
                            f"Page {i} extraction error: "
                            f"{str(e)}"
                        )

                        continue

        except Exception as e:

            print(
                "[EditalService] PDF Extraction Error:",
                str(e),
            )

            raise Exception(
                "Erro ao processar PDF."
            )

        return "\n".join(text_parts)

    # =========================================================
    # TEXT CLEANING
    # =========================================================

    @staticmethod
    def _clean_text(
        text: str,
    ) -> str:

        if not text:
            return ""

        # Remove excessive whitespace
        text = re.sub(
            r"\s+",
            " ",
            text,
        )

        # Remove repeated separators
        text = re.sub(
            r"\.{2,}",
            ".",
            text,
        )

        # Remove null chars
        text = text.replace(
            "\x00",
            ""
        )

        text = text.strip()

        return text[
            : EditalService.MAX_CHARS
        ]

    # =========================================================
    # PARSED DATA VALIDATION
    # =========================================================

    @staticmethod
    def _validate_parsed_data(
        data: Dict,
    ) -> Dict:

        if not data:

            raise Exception(
                "A IA não conseguiu interpretar o edital."
            )

        subjects = data.get(
            "subjects",
            [],
        )

        if not isinstance(
            subjects,
            list,
        ):

            raise Exception(
                "Estrutura inválida de disciplinas."
            )

        validated_subjects = []

        for subject in subjects:

            if not isinstance(
                subject,
                dict,
            ):
                continue

            subject_name = (
                subject.get("name")
                or ""
            ).strip()

            if not subject_name:
                continue

            topics = subject.get(
                "topics",
                [],
            )

            valid_topics = []

            for topic in topics:

                if not isinstance(
                    topic,
                    dict,
                ):
                    continue

                topic_name = (
                    topic.get("name")
                    or ""
                ).strip()

                if not topic_name:
                    continue

                valid_topics.append({

                    "name": topic_name,

                    "importance_weight": float(
                        topic.get(
                            "importance_weight",
                            1.0,
                        )
                    ),

                    "frequency_weight": float(
                        topic.get(
                            "frequency_weight",
                            1.0,
                        )
                    ),
                })

            # Ignore empty subjects
            if not valid_topics:
                continue

            validated_subjects.append({

                "name": subject_name,

                "topics": valid_topics,
            })

        # =====================================================
        # HARD VALIDATION
        # =====================================================

        if not validated_subjects:

            raise Exception(
                "A IA não conseguiu identificar disciplinas válidas no edital."
            )

        return {

            "name": (
                data.get("name")
                or "Novo Concurso"
            ),

            "banca": (
                data.get("banca")
                or "Banca não identificada"
            ),

            "exam_date": data.get(
                "exam_date"
            ),

            "subjects": validated_subjects,
        }

    # =========================================================
    # DATABASE PERSISTENCE
    # =========================================================

    @staticmethod
    def _persist_exam(
        db: Session,
        data: Dict,
    ) -> ExamProfile:

        exam_date = None

        try:

            if data.get("exam_date"):

                exam_date = datetime.strptime(

                    data["exam_date"],

                    "%Y-%m-%d",

                ).date()

        except Exception:

            exam_date = None

        exam = ExamProfile(

            name=data.get(
                "name",
                "Novo Concurso",
            ),

            banca=data.get(
                "banca",
                "Banca não identificada",
            ),

            exam_date=exam_date,
        )

        db.add(exam)

        db.flush()

        db.refresh(exam)

        return exam