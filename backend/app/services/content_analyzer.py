from typing import List, Tuple, Optional, Dict
import logging

try:
    import torch
    from transformers import AutoTokenizer, AutoModelForSequenceClassification
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False
    torch = None
    AutoTokenizer = None
    AutoModelForSequenceClassification = None

from app.models.screenplay import Screenplay, Scene, Dialogue
from app.models.analysis import (
    ViolationType,
    SeverityLevel,
    ViolationInstance,
    SceneAnalysis,
    AgeRating
)
from app.utils.dictionaries import ViolationDictionaries
from app.utils.text_utils import TextProcessor
from app.config import settings

# Import ML classifier
try:
    from app.models.ml_classifier import EnsembleAgeRatingModel
    ML_CLASSIFIER_AVAILABLE = True
except ImportError:
    ML_CLASSIFIER_AVAILABLE = False
    logger.warning("ML Classifier not available")


logger = logging.getLogger(__name__)


class ContentAnalyzer:
    """
    Analyze screenplay content for age-inappropriate material.
    Uses both dictionary-based and ML-based approaches.
    """

    def __init__(self, use_ml: bool = True):
        self.text_processor = TextProcessor()
        self.use_ml = use_ml and ML_CLASSIFIER_AVAILABLE and TORCH_AVAILABLE

        if TORCH_AVAILABLE:
            self.device = torch.device(settings.DEVICE if torch.cuda.is_available() else "cpu")
        else:
            self.device = None
            logger.warning("PyTorch not available. Using dictionary-based analysis only.")

        # Initialize ML model if available
        self.ml_model = None
        if self.use_ml:
            try:
                logger.info(f"Initializing ML-based classifier on {self.device}")
                self.ml_model = EnsembleAgeRatingModel(
                    model_name=settings.MODEL_NAME,
                    device=str(self.device)
                )
                # Load models lazily (will be loaded on first use)
                logger.info("ML classifier initialized successfully")
            except Exception as e:
                logger.warning(f"Could not initialize ML classifier: {e}. Using dictionary-based approach only.")
                self.ml_model = None
                self.use_ml = False

        # Fallback to basic tokenizer
        try:
            if not self.ml_model:
                logger.info(f"Loading fallback tokenizer {settings.MODEL_NAME}")
                self.tokenizer = AutoTokenizer.from_pretrained(settings.MODEL_NAME)
                self.model = None
                logger.info("Fallback tokenizer loaded")
        except Exception as e:
            logger.warning(f"Could not load tokenizer: {e}. Using pure dictionary-based approach.")
            self.tokenizer = None
            self.model = None

    def analyze_screenplay(self, screenplay: Screenplay) -> List[SceneAnalysis]:

        scene_analyses = []

        for scene in screenplay.scenes:
            analysis = self.analyze_scene(scene)
            scene_analyses.append(analysis)

        return scene_analyses

    def analyze_scene(self, scene: Scene) -> SceneAnalysis:

        violations = []

        scene_text = self._get_scene_text(scene)

        for violation_type in [
            ViolationType.VIOLENCE,
            ViolationType.PROFANITY,
            ViolationType.EROTIC,
            ViolationType.ALCOHOL_DRUGS,
            ViolationType.SCARY
        ]:
            violations.extend(
                self._detect_violations(
                    scene_text,
                    scene.scene_number,
                    scene.start_page,
                    scene.start_line,
                    violation_type
                )
            )

        suggested_rating = self._get_scene_rating(violations)
        is_problematic = len(violations) > 0 and any(
            v.severity in [SeverityLevel.MODERATE, SeverityLevel.SEVERE]
            for v in violations
        )

        return SceneAnalysis(
            scene_number=scene.scene_number,
            violations=violations,
            suggested_rating=suggested_rating,
            is_problematic=is_problematic
        )

    def _get_scene_text(self, scene: Scene) -> str:
        parts = []

        parts.extend(scene.action)

        for dialogue in scene.dialogues:
            if dialogue.character:
                parts.append(f"{dialogue.character}: {dialogue.text}")
            else:
                parts.append(dialogue.text)

        return ' '.join(parts)

    def _detect_violations(
        self,
        text: str,
        scene_number: int,
        page_number: int,
        line_number: int,
        violation_type: ViolationType
    ) -> List[ViolationInstance]:

        violations = []

        # Dictionary-based detection
        keywords_found = ViolationDictionaries.find_keywords_in_text(text, violation_type)

        if keywords_found:
            text_lower = text.lower()

            for keyword in keywords_found:
                pos = text_lower.find(keyword)
                if pos == -1:
                    continue

                context = self.text_processor.extract_context(text, pos, context_size=150)

                severity = self._classify_severity(
                    context,
                    violation_type,
                    keyword
                )

                recommendation = self._generate_recommendation(
                    violation_type,
                    severity,
                    keyword
                )

                # Снижаем уверенность для словарного подхода
                # ML будет более точным
                confidence = 0.6 if severity == SeverityLevel.MILD else 0.75

                violation = ViolationInstance(
                    violation_type=violation_type,
                    severity=severity,
                    text=keyword,
                    context=context,
                    scene_number=scene_number,
                    line_number=line_number,
                    page_number=page_number,
                    keywords_found=[keyword],
                    confidence=confidence,
                    recommendation=recommendation,
                    is_false_positive=False
                )

                violations.append(violation)

        # ML-based detection for additional violations (if enabled)
        if self.use_ml and self.ml_model:
            try:
                ml_violations = self._detect_ml_violations(
                    text,
                    scene_number,
                    page_number,
                    line_number,
                    violation_type
                )
                violations.extend(ml_violations)
            except Exception as e:
                logger.warning(f"ML violation detection failed: {e}")

        violations = self._deduplicate_violations(violations)

        return violations

    def _detect_ml_violations(
        self,
        text: str,
        scene_number: int,
        page_number: int,
        line_number: int,
        violation_type: ViolationType
    ) -> List[ViolationInstance]:
        """
        Use ML model to detect violations that may be missed by dictionary
        """
        violations = []

        # Predict violations using ML
        predicted_violations = self.ml_model.predict_violations(text, threshold=0.6)

        # Filter for the specific violation type
        for pred_type, confidence in predicted_violations:
            if pred_type == violation_type.value:
                # Get severity
                severity_str, severity_conf = self.ml_model.predict_severity(
                    text,
                    violation_type.value
                )

                severity_map = {
                    "None": SeverityLevel.NONE,
                    "Mild": SeverityLevel.MILD,
                    "Moderate": SeverityLevel.MODERATE,
                    "Severe": SeverityLevel.SEVERE
                }
                severity = severity_map.get(severity_str, SeverityLevel.MODERATE)

                # Only add if severity is not None
                if severity != SeverityLevel.NONE:
                    recommendation = self._generate_recommendation(
                        violation_type,
                        severity,
                        "ML-detected content"
                    )

                    violation = ViolationInstance(
                        violation_type=violation_type,
                        severity=severity,
                        text="ML-detected violation",
                        context=text[:200],
                        scene_number=scene_number,
                        line_number=line_number,
                        page_number=page_number,
                        keywords_found=["ML-detected"],
                        confidence=float(confidence),
                        recommendation=recommendation,
                        is_false_positive=False
                    )

                    violations.append(violation)

        return violations

    def _classify_severity(
        self,
        context: str,
        violation_type: ViolationType,
        keyword: str
    ) -> SeverityLevel:
        """
        Classify severity using ML model if available, otherwise use rule-based approach
        """
        # Try ML-based classification first
        if self.use_ml and self.ml_model:
            try:
                severity_str, confidence = self.ml_model.predict_severity(
                    context,
                    violation_type.value
                )
                # Map string to enum
                severity_map = {
                    "None": SeverityLevel.NONE,
                    "Mild": SeverityLevel.MILD,
                    "Moderate": SeverityLevel.MODERATE,
                    "Severe": SeverityLevel.SEVERE
                }
                return severity_map.get(severity_str, SeverityLevel.MILD)
            except Exception as e:
                logger.warning(f"ML severity classification failed: {e}. Using rule-based fallback.")

        # Rule-based fallback - более мягкий подход
        context_lower = context.lower()

        # Profanity - всегда строго
        if violation_type == ViolationType.PROFANITY:
            return SeverityLevel.SEVERE

        # Violence - градация по серьезности
        if violation_type == ViolationType.VIOLENCE:
            # Severe: явное описание смерти, крови, пыток
            severe_violence = ['труп', 'мертв', 'убийство', 'убил', 'изнасилование', 'пытка', 'кровь']
            if any(word in context_lower for word in severe_violence):
                return SeverityLevel.SEVERE

            # Moderate: драки, оружие
            moderate_violence = ['драка', 'выстрел', 'оружие', 'ранен', 'избить']
            if any(word in context_lower for word in moderate_violence):
                return SeverityLevel.MODERATE

            # Mild: упоминание насилия без деталей
            return SeverityLevel.MILD

        # Erotic - градация
        if violation_type == ViolationType.EROTIC:
            # Severe: откровенное описание
            severe_erotic = ['секс', 'оргазм', 'обнаженн', 'голый', 'эрекция', 'проститут']
            if any(word in context_lower for word in severe_erotic):
                return SeverityLevel.SEVERE

            # Moderate: романтические сцены
            moderate_erotic = ['страстно', 'ласка', 'возбужден', 'соблазн']
            if any(word in context_lower for word in moderate_erotic):
                return SeverityLevel.MODERATE

            # Mild: поцелуи, упоминание постели/спальни в контексте
            # "постель", "кровать", "поцелуй" - не всегда эротика
            mild_erotic = ['поцелуй', 'целова']
            if any(word in context_lower for word in mild_erotic):
                return SeverityLevel.MILD

            # Очень мягкий контент
            return SeverityLevel.NONE

        # Alcohol/Drugs
        if violation_type == ViolationType.ALCOHOL_DRUGS:
            severe_drugs = ['наркотик', 'героин', 'кокаин', 'доза', 'торчать', 'ломка']
            if any(word in context_lower for word in severe_drugs):
                return SeverityLevel.SEVERE

            moderate_alcohol = ['пьян', 'напиться', 'похмелье', 'водка']
            if any(word in context_lower for word in moderate_alcohol):
                return SeverityLevel.MODERATE

            # Mild: просто упоминание алкоголя
            return SeverityLevel.MILD

        # Scary
        if violation_type == ViolationType.SCARY:
            severe_scary = ['ужас', 'кошмар', 'монстр', 'демон']
            if any(word in context_lower for word in severe_scary):
                return SeverityLevel.SEVERE

            moderate_scary = ['страх', 'пугающ', 'паника']
            if any(word in context_lower for word in moderate_scary):
                return SeverityLevel.MODERATE

            return SeverityLevel.MILD

        # Default: Mild
        return SeverityLevel.MILD

    def _generate_recommendation(
        self,
        violation_type: ViolationType,
        severity: SeverityLevel,
        keyword: str
    ) -> str:

        recommendations = {
            ViolationType.PROFANITY: {
                SeverityLevel.SEVERE: "Удалить ненормативную лексику или заменить на нейтральные выражения. Любая нецензурная лексика автоматически повышает рейтинг до 16+/18+.",
                SeverityLevel.MODERATE: "Рассмотреть замену на более мягкие выражения.",
                SeverityLevel.MILD: "Проверить необходимость использования данного слова."
            },
            ViolationType.VIOLENCE: {
                SeverityLevel.SEVERE: "Сцена содержит жестокие элементы. Рекомендуется смягчить описание или убрать графические детали для снижения рейтинга.",
                SeverityLevel.MODERATE: "Можно смягчить описание действий или последствий для снижения рейтинга.",
                SeverityLevel.MILD: "Сцена содержит умеренное насилие, допустимое для текущего рейтинга."
            },
            ViolationType.EROTIC: {
                SeverityLevel.SEVERE: "Эротический контент. Необходимо удалить откровенные описания для снижения рейтинга.",
                SeverityLevel.MODERATE: "Рассмотреть смягчение романтических/эротических сцен.",
                SeverityLevel.MILD: "Контент приемлем для текущего рейтинга."
            },
            ViolationType.ALCOHOL_DRUGS: {
                SeverityLevel.SEVERE: "Демонстрация употребления наркотиков. Рекомендуется убрать или не показывать процесс употребления.",
                SeverityLevel.MODERATE: "Упоминание алкоголя/наркотиков. Можно уменьшить акцент на данной теме.",
                SeverityLevel.MILD: "Косвенное упоминание, допустимо для текущего рейтинга."
            },
            ViolationType.SCARY: {
                SeverityLevel.SEVERE: "Очень пугающая сцена. Рекомендуется смягчить для младших возрастных категорий.",
                SeverityLevel.MODERATE: "Умеренно пугающая сцена. Проверить соответствие целевой аудитории.",
                SeverityLevel.MILD: "Легкая напряженность, допустимо для большинства рейтингов."
            }
        }

        return recommendations.get(violation_type, {}).get(
            severity,
            "Проверить содержание на соответствие целевому рейтингу."
        )

    def _deduplicate_violations(
        self,
        violations: List[ViolationInstance]
    ) -> List[ViolationInstance]:
        if not violations:
            return violations

        unique_violations = []
        seen_contexts = set()

        for violation in violations:
            context_key = violation.context[:50].strip()

            if context_key not in seen_contexts:
                unique_violations.append(violation)
                seen_contexts.add(context_key)

        return unique_violations

    def _get_scene_rating(self, violations: List[ViolationInstance]) -> AgeRating:
        """
        Determine age rating based on violations.
        More conservative approach - default to lower ratings.
        """
        if not violations:
            return AgeRating.ZERO_PLUS

        # Count violations by severity (only high confidence)
        severe_count = 0
        moderate_count = 0
        mild_count = 0
        has_profanity = False

        for violation in violations:
            # Only count violations with confidence >= 75%
            if violation.confidence < 0.75:
                continue

            if violation.violation_type == ViolationType.PROFANITY:
                has_profanity = True

            if violation.severity == SeverityLevel.SEVERE:
                severe_count += 1
            elif violation.severity == SeverityLevel.MODERATE:
                moderate_count += 1
            elif violation.severity == SeverityLevel.MILD:
                mild_count += 1

        # Profanity always 18+
        if has_profanity:
            return AgeRating.EIGHTEEN_PLUS

        # Severe violations
        if severe_count >= 2:
            # Multiple severe -> 18+
            return AgeRating.EIGHTEEN_PLUS
        elif severe_count == 1:
            # Single severe -> 16+ (not 18+ unless really bad)
            return AgeRating.SIXTEEN_PLUS

        # Moderate violations
        if moderate_count >= 4:
            # Lots of moderate -> 16+
            return AgeRating.SIXTEEN_PLUS
        elif moderate_count >= 2:
            # Some moderate -> 12+
            return AgeRating.TWELVE_PLUS
        elif moderate_count == 1:
            # Single moderate -> could be 6+ or 12+, default to lower
            return AgeRating.SIX_PLUS

        # Mild violations
        if mild_count > 0:
            return AgeRating.SIX_PLUS

        # No violations
        return AgeRating.ZERO_PLUS
