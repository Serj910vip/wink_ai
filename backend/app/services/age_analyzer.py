import json
import re
import os
from typing import List, Dict, Any
from docx import Document

class OfflineAgeCategoryAnalyzer:
    def __init__(self):
        self.category_patterns = self._initialize_patterns()
        
    def _initialize_patterns(self) -> Dict[str, Dict]:
        """Инициализация паттернов для категорий"""
        return {
            "Эротика": {
                "patterns": [
                    r'\b(секс|интим|эротик|обнажен|половой|совокуплени|ласк[аы]|страстн)\w*',
                    r'\b(тело|прикосновени|поцелуй|желани|влечени)\w*',
                    r'\b(любовь|роман|чувств[ао]|обнима|нежност)\w*'
                ],
                "weights": [0.8, 0.6, 0.4],
                "age_category": "18+"
            },
            "Насилие": {
                "patterns": [
                    r'\b(убийств|убил|зарезал|застрелил|пытк|изнасиловани)\w*',
                    r'\b(бить|избивать|драк|кров|ран|жесток)\w*',
                    r'\b(боль|страдани|конфликт|агресси|угрож)\w*'
                ],
                "weights": [0.9, 0.7, 0.5],
                "age_category": "16+"
            },
            "Ненормативная лексика": {
                "patterns": [
                    r'\b(блять|блядь|ху[йюя]|пизда|ебать|ебал|выебан)\w*',
                    r'\b(сука|мудак|говно|дерьмо|хер|падл[аы])\w*',
                    r'\b(черт|прокляти|дьявол|адск)\w*'
                ],
                "weights": [1.0, 0.8, 0.3],
                "age_category": "18+"
            },
            "Наркотики": {
                "patterns": [
                    r'\b(наркотик|героин|кокаин|метамфетамин|доз[аы]|наркоман)\w*',
                    r'\b(алкогол|пьян|выпивк|опьянени|кур[иь]т|сигарет)\w*',
                    r'\b(табак|никотин|бутылк|зависимост|спирт)\w*'
                ],
                "weights": [0.9, 0.7, 0.5],
                "age_category": "18+"
            },
            "Дискриминация": {
                "patterns": [
                    r'\b(расизм|нацизм|фашизм|гомофоби|ксенофоби)\w*',
                    r'\b(ненавидет|презират|оскорбля|унижа|дискриминаци)\w*',
                    r'\b(туп[ой]|урод|дебил|идиот|дурак|уродин)\w*'
                ],
                "weights": [0.8, 0.7, 0.6],
                "age_category": "16+"
            }
        }
    
    def analyze_text(self, text: str) -> List[Dict]:
        """Анализ текста на наличие возрастных категорий"""
        results = []
        text_lower = text.lower()
        
        for category, data in self.category_patterns.items():
            confidence = 0.0
            found_matches = []
            
            for i, pattern in enumerate(data["patterns"]):
                matches = re.findall(pattern, text_lower)
                if matches:
                    found_matches.extend(matches)
                    confidence += data["weights"][i] * len(matches)
            
            if found_matches:
                # Нормализуем уверенность
                confidence = min(confidence / 2, 1.0)
                
                results.append({
                    "category": category,
                    "confidence": round(confidence, 3),
                    "reason": f"Найдены совпадения: {', '.join(set(found_matches))}",
                    "age_category": data["age_category"],
                    "matches": list(set(found_matches))
                })
        
        return results

class OfflineRecommendationGenerator:
    def __init__(self):
        self.replacement_rules = {
            "Эротика": {
                "страстно": "нежно",
                "желание": "чувство",
                "тело": "силуэт",
                "обнаженный": "легко одетый",
                "прикосновение": "взгляд",
                "интимный": "личный",
                "ласкать": "нежно прикасаться",
                "секс": "отношения",
                "половой": "личный"
            },
            "Насилие": {
                "убил": "остановил",
                "кровь": "краска",
                "бить": "останавливать",
                "боль": "дискомфорт",
                "жестокий": "решительный",
                "драка": "спор",
                "рана": "царапина",
                "убийство": "происшествие"
            },
            "Ненормативная лексика": {
                "блять": "блин",
                "блядь": "блин",
                "хуй": "нечто",
                "пизда": "ситуация",
                "ебать": "удивительно",
                "сука": "собака",
                "мудак": "нехороший человек",
                "говно": "плохая вещь",
                "дерьмо": "неприятность"
            },
            "Наркотики": {
                "наркотик": "лекарство",
                "алкоголь": "напиток",
                "пьяный": "веселый",
                "курить": "дышать",
                "доза": "порция",
                "опьянение": "радость",
                "героин": "вещество",
                "кокаин": "порошок"
            },
            "Дискриминация": {
                "тупой": "непонятливый",
                "урод": "необычный человек",
                "дебил": "человек с особенностями",
                "ненавидеть": "не принимать",
                "расизм": "непонимание",
                "дискриминация": "разное отношение"
            }
        }
    
    def generate_recommendations(self, text: str, category: str) -> Dict[str, str]:
        """Генерация рекомендаций для текста"""
        if category not in self.replacement_rules:
            return {
                "positive": text,
                "negative": text
            }
        
        positive_version = text
        replacements = self.replacement_rules[category]
        
        # Сортируем замены по длине (сначала длинные слова)
        sorted_replacements = sorted(replacements.items(), key=lambda x: len(x[0]), reverse=True)
        
        for old_word, new_word in sorted_replacements:
            # Используем regex для замены с учетом границ слов
            pattern = r'\b' + re.escape(old_word) + r'\b'
            positive_version = re.sub(pattern, new_word, positive_version, flags=re.IGNORECASE)
        
        return {
            "positive": positive_version,
            "negative": text  # Оригинал для негативной рекомендации
        }

class DocumentProcessor:
    def __init__(self):
        self.analyzer = OfflineAgeCategoryAnalyzer()
        self.recommendation_generator = OfflineRecommendationGenerator()
    
    def extract_text_from_docx(self, file_path: str) -> List[Dict]:
        """Извлечение текста из DOCX файла"""
        try:
            doc = Document(file_path)
            text_blocks = []
            position = 0
            
            for i, paragraph in enumerate(doc.paragraphs):
                if paragraph.text.strip():
                    text = paragraph.text
                    text_blocks.append({
                        "text": text,
                        "start": position,
                        "end": position + len(text),
                        "paragraph_index": i
                    })
                    position += len(text) + 1
            
            print(f"📖 Извлечено {len(text_blocks)} параграфов")
            return text_blocks
        except Exception as e:
            print(f"❌ Ошибка чтения DOCX: {e}")
            return []
    
    def split_into_sentences(self, text_blocks: List[Dict]) -> List[Dict]:
        """Разбивка текста на предложения"""
        sentences = []
        
        for block in text_blocks:
            # Простая разбивка по знакам препинания
            simple_sents = re.split(r'[.!?]+', block["text"])
            current_pos = block["start"]
            
            for sent in simple_sents:
                sent_text = sent.strip()
                if len(sent_text) > 3:  # Игнорируем слишком короткие фрагменты
                    sentences.append({
                        "text": sent_text,
                        "start": current_pos,
                        "end": current_pos + len(sent_text),
                        "original_block": block
                    })
                current_pos += len(sent) + 1
        
        print(f"📝 Разбито на {len(sentences)} предложений")
        return sentences

class AgeCategoryReviewSystem:
    def __init__(self):
        self.processor = DocumentProcessor()
        print("🚀 Оффлайн система анализа возрастных категорий инициализирована!")
    
    def analyze_document(self, file_path: str) -> Dict[str, Any]:
        """Анализ документа на возрастные категории"""
        print("="*50)
        print("📊 АНАЛИЗ ДОКУМЕНТА")
        print("="*50)
        
        # Проверяем существование файла
        if not os.path.exists(file_path):
            return {
                "review": {
                    "ageCategory": "0+",
                    "categories": [],
                    "error": f"Файл {file_path} не найден"
                }
            }
        
        print("📄 Чтение документа...")
        text_blocks = self.processor.extract_text_from_docx(file_path)
        
        if not text_blocks:
            return {
                "review": {
                    "ageCategory": "0+",
                    "categories": [],
                    "error": "Не удалось извлечь текст из документа"
                }
            }
        
        print("🔍 Разбивка на предложения...")
        sentences = self.processor.split_into_sentences(text_blocks)
        
        print(f"🤖 Анализ {len(sentences)} предложений...")
        categories_findings = {}
        
        for i, sentence in enumerate(sentences):
            if i > 0 and i % 10 == 0:
                print(f"   Обработано {i}/{len(sentences)} предложений...")
            
            analyses = self.processor.analyzer.analyze_text(sentence["text"])
            
            for analysis in analyses:
                category = analysis["category"]
                if category not in categories_findings:
                    categories_findings[category] = []
                
                recommendations = self.processor.recommendation_generator.generate_recommendations(
                    sentence["text"], category
                )
                
                categories_findings[category].append({
                    "line": sentence["text"],
                    "lineStart": sentence["start"],
                    "lineEnd": sentence["end"],
                    "confidence": analysis["confidence"],
                    "reason": analysis["reason"],
                    "recommendationPositive": recommendations["positive"],
                    "recommendationNegative": recommendations["negative"],
                    "matches": analysis.get("matches", [])
                })
        
        # Определение общей возрастной категории
        overall_age_category = self._determine_overall_age_category(categories_findings)
        
        # Формирование результата
        result_categories = []
        for category_name, findings in categories_findings.items():
            if findings:
                # Сортируем по уверенности и берем топ-5
                findings.sort(key=lambda x: x["confidence"], reverse=True)
                result_categories.append({
                    "name": category_name,
                    "ageCategory": self._get_category_age(category_name),
                    "find": findings[:5]
                })
        
        print("✅ Анализ завершен!")
        return {
            "review": {
                "ageCategory": overall_age_category,
                "categories": result_categories,
                "analysisSummary": {
                    "totalSentences": len(sentences),
                    "categoriesFound": len(result_categories),
                    "totalFindings": sum(len(cat["find"]) for cat in result_categories)
                }
            }
        }
    
    def _determine_overall_age_category(self, categories_findings: Dict) -> str:
        """Определение общей возрастной категории документа"""
        age_hierarchy = ["0+", "6+", "12+", "16+", "18+"]
        max_age = "0+"
        
        category_ages = {
            "Эротика": "18+",
            "Ненормативная лексика": "18+",
            "Наркотики": "18+", 
            "Насилие": "16+",
            "Дискриминация": "16+"
        }
        
        for category, findings in categories_findings.items():
            if findings:
                category_age = category_ages.get(category, "18+")
                # Если есть находки с высокой уверенностью, учитываем категорию
                high_confidence_findings = [f for f in findings if f["confidence"] > 0.7]
                if high_confidence_findings:
                    if age_hierarchy.index(category_age) > age_hierarchy.index(max_age):
                        max_age = category_age
        
        return max_age
    
    def _get_category_age(self, category: str) -> str:
        """Получение возрастной категории для конкретной категории"""
        category_ages = {
            "Эротика": "18+",
            "Ненормативная лексика": "18+",
            "Наркотики": "18+",
            "Насилие": "16+", 
            "Дискриминация": "16+"
        }
        return category_ages.get(category, "18+")
