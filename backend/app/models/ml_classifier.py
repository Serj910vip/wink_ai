"""
ML-based Age Rating Classifier using pre-trained Russian BERT models.
This module provides ensemble classification for age ratings and violation severity.
"""

import logging
from typing import Dict, List, Tuple, Optional
import numpy as np

# TODO проверить работу логики в связи с изменениями
import torch
import torch.nn as nn
from transformers import AutoTokenizer, AutoModel
from sklearn.preprocessing import LabelEncoder
TORCH_AVAILABLE = True

logger = logging.getLogger(__name__)


class AgeRatingClassifier(nn.Module):
    """
    Neural network classifier for age rating prediction.
    """

    def __init__(self, bert_model_name: str, num_classes: int = 5, dropout: float = 0.3):
        super().__init__()
        if not TORCH_AVAILABLE:
            raise ImportError("PyTorch is not available")

        self.bert = AutoModel.from_pretrained(bert_model_name)
        self.dropout = nn.Dropout(dropout)
        self.classifier = nn.Linear(self.bert.config.hidden_size, num_classes)

    def forward(self, input_ids, attention_mask):
        outputs = self.bert(input_ids=input_ids, attention_mask=attention_mask)
        pooled_output = outputs.last_hidden_state[:, 0, :]  # [CLS] token
        pooled_output = self.dropout(pooled_output)
        logits = self.classifier(pooled_output)
        return logits


class ViolationClassifier(nn.Module):
    """
    Multi-label classifier for violation type detection.
    """

    def __init__(self, bert_model_name: str, num_violation_types: int = 5, dropout: float = 0.3):
        super().__init__()
        if not TORCH_AVAILABLE:
            raise ImportError("PyTorch is not available")

        self.bert = AutoModel.from_pretrained(bert_model_name)
        self.dropout = nn.Dropout(dropout)
        self.classifier = nn.Linear(self.bert.config.hidden_size, num_violation_types)

    def forward(self, input_ids, attention_mask):
        outputs = self.bert(input_ids=input_ids, attention_mask=attention_mask)
        pooled_output = outputs.last_hidden_state[:, 0, :]
        pooled_output = self.dropout(pooled_output)
        logits = self.classifier(pooled_output)
        return torch.sigmoid(logits)


class SeverityClassifier(nn.Module):
    """
    Classifier for violation severity level.
    """

    def __init__(self, bert_model_name: str, num_severity_levels: int = 4, dropout: float = 0.3):
        super().__init__()
        if not TORCH_AVAILABLE:
            raise ImportError("PyTorch is not available")

        self.bert = AutoModel.from_pretrained(bert_model_name)
        self.dropout = nn.Dropout(dropout)
        self.classifier = nn.Linear(self.bert.config.hidden_size, num_severity_levels)

    def forward(self, input_ids, attention_mask):
        outputs = self.bert(input_ids=input_ids, attention_mask=attention_mask)
        pooled_output = outputs.last_hidden_state[:, 0, :]
        pooled_output = self.dropout(pooled_output)
        logits = self.classifier(pooled_output)
        return logits


class EnsembleAgeRatingModel:
    """
    Ensemble model for age rating classification using multiple approaches:
    1. Direct age rating prediction
    2. Violation type detection + severity assessment
    3. Rule-based fallback
    """

    # Class mappings
    AGE_RATINGS = ["0+", "6+", "12+", "16+", "18+"]
    VIOLATION_TYPES = ["violence", "profanity", "erotic", "alcohol_drugs", "scary"]
    SEVERITY_LEVELS = ["None", "Mild", "Moderate", "Severe"]

    def __init__(self, model_name: str = "cointegrated/rubert-tiny2", device: str = "cpu"):
        """
        Initialize the ensemble model.

        Args:
            model_name: Name of the pre-trained BERT model
            device: Device to run the model on ('cpu' or 'cuda')
        """
        if not TORCH_AVAILABLE:
            raise ImportError("PyTorch and transformers are required for ML classifier")

        self.device = torch.device(device)
        self.model_name = model_name
        self.tokenizer = None
        self.age_rating_model = None
        self.violation_model = None
        self.severity_model = None
        self._models_loaded = False

        logger.info(f"Initialized EnsembleAgeRatingModel with {model_name} on {device}")

    def _lazy_load_models(self):
        """Lazy load models only when needed"""
        if self._models_loaded:
            return

        try:
            logger.info("Loading tokenizer and models...")
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)

            # Try to load pre-trained models
            try:
                self.age_rating_model = AgeRatingClassifier(self.model_name, num_classes=5)
                self.age_rating_model.load_state_dict(
                    torch.load("models/age_rating_classifier.pt", map_location=self.device)
                )
                self.age_rating_model.to(self.device)
                self.age_rating_model.eval()
                logger.info("Loaded pre-trained age rating model")
            except Exception as e:
                logger.warning(f"Could not load age rating model: {e}. Using fallback.")
                self.age_rating_model = None

            try:
                self.violation_model = ViolationClassifier(self.model_name, num_violation_types=5)
                self.violation_model.load_state_dict(
                    torch.load("models/violation_classifier.pt", map_location=self.device)
                )
                self.violation_model.to(self.device)
                self.violation_model.eval()
                logger.info("Loaded pre-trained violation model")
            except Exception as e:
                logger.warning(f"Could not load violation model: {e}. Using fallback.")
                self.violation_model = None

            try:
                self.severity_model = SeverityClassifier(self.model_name, num_severity_levels=4)
                self.severity_model.load_state_dict(
                    torch.load("models/severity_classifier.pt", map_location=self.device)
                )
                self.severity_model.to(self.device)
                self.severity_model.eval()
                logger.info("Loaded pre-trained severity model")
            except Exception as e:
                logger.warning(f"Could not load severity model: {e}. Using fallback.")
                self.severity_model = None

            self._models_loaded = True

        except Exception as e:
            logger.error(f"Error loading models: {e}")
            raise

    def predict_age_rating(self, text: str) -> Tuple[str, float]:
        """
        Predict age rating for given text.

        Args:
            text: Input text to classify

        Returns:
            Tuple of (age_rating, confidence)
        """
        self._lazy_load_models()

        if not self.age_rating_model or not self.tokenizer:
            # Fallback to rule-based
            return self._fallback_age_rating(text)

        try:
            # Tokenize input
            inputs = self.tokenizer(
                text,
                return_tensors="pt",
                truncation=True,
                max_length=512,
                padding=True
            )
            # Remove token_type_ids if present (not needed for RuBERT)
            inputs = {k: v.to(self.device) for k, v in inputs.items() if k != 'token_type_ids'}

            # Get predictions
            with torch.no_grad():
                logits = self.age_rating_model(**inputs)
                probs = torch.softmax(logits, dim=-1)
                confidence, pred_idx = torch.max(probs, dim=-1)

            age_rating = self.AGE_RATINGS[pred_idx.item()]
            confidence_score = confidence.item()

            return age_rating, confidence_score

        except Exception as e:
            logger.error(f"Error in age rating prediction: {e}")
            return self._fallback_age_rating(text)

    def predict_violations(self, text: str, threshold: float = 0.5) -> List[Tuple[str, float]]:
        """
        Predict violation types present in text.

        Args:
            text: Input text to analyze
            threshold: Confidence threshold for detection

        Returns:
            List of tuples (violation_type, confidence)
        """
        self._lazy_load_models()

        if not self.violation_model or not self.tokenizer:
            return []

        try:
            # Tokenize input
            inputs = self.tokenizer(
                text,
                return_tensors="pt",
                truncation=True,
                max_length=512,
                padding=True
            )
            # Remove token_type_ids if present (not needed for RuBERT)
            inputs = {k: v.to(self.device) for k, v in inputs.items() if k != 'token_type_ids'}

            # Get predictions
            with torch.no_grad():
                probs = self.violation_model(**inputs)
                probs = probs.cpu().numpy()[0]

            # Filter by threshold
            violations = []
            for i, prob in enumerate(probs):
                if prob >= threshold:
                    violations.append((self.VIOLATION_TYPES[i], float(prob)))

            return violations

        except Exception as e:
            logger.error(f"Error in violation prediction: {e}")
            return []

    def predict_severity(self, text: str, violation_type: str) -> Tuple[str, float]:
        """
        Predict severity level for a specific violation type.

        Args:
            text: Input text containing violation
            violation_type: Type of violation to assess

        Returns:
            Tuple of (severity_level, confidence)
        """
        self._lazy_load_models()

        if not self.severity_model or not self.tokenizer:
            return self._fallback_severity(text), 0.5

        try:
            # Tokenize input
            inputs = self.tokenizer(
                text,
                return_tensors="pt",
                truncation=True,
                max_length=512,
                padding=True
            )
            # Remove token_type_ids if present (not needed for RuBERT)
            inputs = {k: v.to(self.device) for k, v in inputs.items() if k != 'token_type_ids'}

            # Get predictions
            with torch.no_grad():
                logits = self.severity_model(**inputs)
                probs = torch.softmax(logits, dim=-1)
                confidence, pred_idx = torch.max(probs, dim=-1)

            severity = self.SEVERITY_LEVELS[pred_idx.item()]
            confidence_score = confidence.item()

            return severity, confidence_score

        except Exception as e:
            logger.error(f"Error in severity prediction: {e}")
            return self._fallback_severity(text), 0.5

    def _fallback_age_rating(self, text: str) -> Tuple[str, float]:
        """Rule-based fallback for age rating - conservative approach"""
        text_lower = text.lower()

        # 18+ - только мат и очень серьезные вещи
        severe_keywords = ['блядь', 'хуй', 'пизд', 'ёб', 'еб', 'изнасилование']
        if any(kw in text_lower for kw in severe_keywords):
            return "18+", 0.8

        # 16+ - серьезное насилие или наркотики
        very_serious = ['труп', 'убийство', 'наркотик', 'героин', 'кокаин']
        if any(kw in text_lower for kw in very_serious):
            return "16+", 0.7

        # 12+ - умеренное насилие
        serious = ['кровь', 'убил', 'избить', 'пытка']
        if any(kw in text_lower for kw in serious):
            return "12+", 0.6

        # 6+ - мягкий контент или нет нарушений
        return "6+", 0.5

    def _fallback_severity(self, text: str) -> str:
        """Rule-based fallback for severity"""
        text_lower = text.lower()

        severe_keywords = ['кровь', 'труп', 'изнасилование', 'наркотик', 'убийство']
        if any(kw in text_lower for kw in severe_keywords):
            return "Severe"

        moderate_keywords = ['драка', 'выстрел', 'алкоголь', 'секс']
        if any(kw in text_lower for kw in moderate_keywords):
            return "Moderate"

        return "Mild"