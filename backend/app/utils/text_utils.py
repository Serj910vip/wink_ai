import re
from typing import List
import razdel
import pymorphy3


class TextProcessor:
    """
    Text processing utilities for Russian language.
    Handles tokenization, lemmatization, and normalization.
    """

    def __init__(self):
        self.morph = pymorphy3.MorphAnalyzer()

    def tokenize(self, text: str) -> List[str]:
        """Tokenize Russian text"""
        tokens = list(razdel.tokenize(text))
        return [token.text for token in tokens]

    def lemmatize(self, word: str) -> str:
        """Get lemma (normal form) of a word"""
        parsed = self.morph.parse(word)[0]
        return parsed.normal_form

    def lemmatize_text(self, text: str) -> str:
        """Lemmatize entire text"""
        tokens = self.tokenize(text)
        lemmas = [self.lemmatize(token) for token in tokens]
        return ' '.join(lemmas)

    def get_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        sentences = list(razdel.sentenize(text))
        return [sent.text for sent in sentences]

    @staticmethod
    def clean_text(text: str) -> str:
        """Clean and normalize text"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep Russian, numbers, and punctuation
        text = re.sub(r'[^\w\s\.\,\!\?\-\:\;\(\)\"\'А-Яа-яЁё0-9]', '', text)
        return text.strip()

    def extract_context(self, text: str, keyword_position: int, context_size: int = 100) -> str:
        """
        Extract context around a keyword position.

        Args:
            text: Full text
            keyword_position: Position of keyword in text
            context_size: Number of characters before and after

        Returns:
            Context string
        """
        start = max(0, keyword_position - context_size)
        end = min(len(text), keyword_position + context_size)

        context = text[start:end]

        # Add ellipsis if truncated
        if start > 0:
            context = '...' + context
        if end < len(text):
            context = context + '...'

        return context