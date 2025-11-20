from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from enum import Enum


class AgeRating(str, Enum):
    ZERO_PLUS = "0+"
    SIX_PLUS = "6+"
    TWELVE_PLUS = "12+"
    SIXTEEN_PLUS = "16+"
    EIGHTEEN_PLUS = "18+"


class ViolationType(str, Enum):
    VIOLENCE = "violence"
    PROFANITY = "profanity"
    EROTIC = "erotic"
    ALCOHOL_DRUGS = "alcohol_drugs"
    SCARY = "scary"
    OTHER = "other"


class SeverityLevel(str, Enum):
    NONE = "None"
    MILD = "Mild"
    MODERATE = "Moderate"
    SEVERE = "Severe"


class ViolationInstance(BaseModel):
    violation_type: ViolationType
    severity: SeverityLevel
    text: str
    context: str
    scene_number: int
    line_number: int
    page_number: int
    keywords_found: List[str] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0)
    recommendation: Optional[str] = None
    is_false_positive: bool = False


class CategoryAnalysis(BaseModel):
    category: ViolationType
    overall_severity: SeverityLevel
    episode_count: int
    affected_scenes_count: int
    percentage_of_scenes: float
    instances: List[ViolationInstance]


class SceneAnalysis(BaseModel):
    scene_number: int
    violations: List[ViolationInstance] = Field(default_factory=list)
    suggested_rating: AgeRating
    is_problematic: bool = False


class AnalysisReport(BaseModel):
    screenplay_id: str
    title: Optional[str] = None
    total_scenes: int
    total_pages: int

    final_rating: AgeRating
    confidence: float = Field(ge=0.0, le=1.0)

    categories: Dict[ViolationType, CategoryAnalysis]

    scenes: List[SceneAnalysis]

    total_violations: int
    problematic_scenes_count: int
    problematic_scenes_percentage: float

    processing_time_seconds: float
    analyzer_model: str


class FeedbackRequest(BaseModel):
    screenplay_id: str
    scene_number: int
    violation_id: Optional[int] = None
    action: str
    comment: Optional[str] = None

    new_violation: Optional[ViolationInstance] = None


class ReanalysisRequest(BaseModel):
    screenplay_id: str
    scene_number: Optional[int] = None
    updated_text: str