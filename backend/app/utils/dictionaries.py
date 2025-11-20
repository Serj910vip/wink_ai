from typing import Dict, List, Set
from app.models.analysis import ViolationType


class ViolationDictionaries:
    """
    Dictionaries of keywords for different violation types.
    These are used for fast initial detection before NLP analysis.
    """

    # Violence-related keywords - только серьезное насилие
    VIOLENCE_KEYWORDS = {
        # Severe violence only
        'убийство', 'убить', 'убийца', 'убил', 'убила',
        'кровь', 'кровавый', 'окровавленный',
        'зарезать', 'ножевое',
        'избить', 'избиение', 'побои',
        'изнасилование',
        'пытка', 'пытать', 'истязание',
        'труп', 'покойник',
        'взрыв', 'бомба', 'взорвать',
        'душить', 'задушить', 'удушение',
        # Убраны общие слова: "удар", "бить", "драка", "выстрел", "война", "оружие"
        # которые часто встречаются в нейтральном контексте
    }

    # Profanity keywords (mild list - extend as needed)
    PROFANITY_KEYWORDS = {
        # Common profanity (examples - extend this list)
        'блядь', 'бля', 'блять',
        'ёбаный', 'ебаный', 'ёб', 'еб',
        'хуй', 'хуя', 'хуи',
        'пизд', 'пизде', 'пизду',
        'сука', 'суки',
        'дерьмо', 'говно',
        'мудак', 'мудила',
        'ублюдок',
        'сволочь',
        # Add more profanity as needed
    }

    # Erotic/Sexual content keywords - только откровенный контент
    EROTIC_KEYWORDS = {
        'секс', 'сексуальный',
        'обнаженный', 'голый', 'нагой', 'раздетый',
        'соски', 'интимный',
        'оргазм', 'кончить',
        'эрекция',
        'проститутка', 'проституция', 'бордель',
        'изнасилование', 'изнасиловать',
        # Убраны: "постель", "спальня", "кровать", "поцелуй", "целовать", "ласка", "гладить"
        # "грудь", "страстно", "соблазн" - слишком общие, часто в нейтральном контексте
    }

    # Alcohol and drugs keywords - только употребление и наркотики
    ALCOHOL_DRUGS_KEYWORDS = {
        # Heavy alcohol use
        'напиться', 'пьяный', 'пьян', 'опьянение',
        'похмелье', 'бухать',

        # Drugs - all drug mentions are serious
        'наркотик', 'наркотики', 'наркоман',
        'героин', 'кокаин', 'марихуана', 'гашиш', 'спайс',
        'амфетамин', 'метамфетамин', 'мет',
        'экстази', 'лсд',
        'доза', 'передоз', 'ломка',
        'торчать',
        'колоться',
        'трава', 'косяк', 'план',
        # Убраны: простые упоминания алкоголя ("водка", "пиво", "вино", "выпить", "бокал")
        # они слишком часто встречаются в нейтральном контексте
    }

    # Scary/frightening content keywords - только действительно страшное
    SCARY_KEYWORDS = {
        'ужас', 'кошмар',
        'вопль',
        'паника',
        'монстр', 'чудовище', 'демон', 'призрак',
        # Убраны общие слова: "страх", "страшный", "крик", "темнота", "подвал",
        # "преследование", "угроза", "опасность" - слишком часто в обычных сценах
    }

    @classmethod
    def get_keywords(cls, violation_type: ViolationType) -> Set[str]:
        """Get keywords for a specific violation type"""
        mapping = {
            ViolationType.VIOLENCE: cls.VIOLENCE_KEYWORDS,
            ViolationType.PROFANITY: cls.PROFANITY_KEYWORDS,
            ViolationType.EROTIC: cls.EROTIC_KEYWORDS,
            ViolationType.ALCOHOL_DRUGS: cls.ALCOHOL_DRUGS_KEYWORDS,
            ViolationType.SCARY: cls.SCARY_KEYWORDS,
        }
        return mapping.get(violation_type, set())

    @classmethod
    def get_all_keywords(cls) -> Dict[ViolationType, Set[str]]:
        """Get all keywords grouped by violation type"""
        return {
            ViolationType.VIOLENCE: cls.VIOLENCE_KEYWORDS,
            ViolationType.PROFANITY: cls.PROFANITY_KEYWORDS,
            ViolationType.EROTIC: cls.EROTIC_KEYWORDS,
            ViolationType.ALCOHOL_DRUGS: cls.ALCOHOL_DRUGS_KEYWORDS,
            ViolationType.SCARY: cls.SCARY_KEYWORDS,
        }

    @classmethod
    def find_keywords_in_text(cls, text: str, violation_type: ViolationType) -> List[str]:
        """Find keywords of a specific type in text"""
        text_lower = text.lower()
        keywords = cls.get_keywords(violation_type)
        found = []

        for keyword in keywords:
            if keyword in text_lower:
                found.append(keyword)

        return found
