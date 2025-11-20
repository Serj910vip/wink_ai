import time
from typing import List, Dict
from collections import defaultdict
import uuid

from app.models.screenplay import Screenplay
from app.models.analysis import (
    AgeRating,
    ViolationType,
    SeverityLevel,
    SceneAnalysis,
    CategoryAnalysis,
    ViolationInstance,
    AnalysisReport
)
from app.config import settings


class RatingEngine:

    RATING_ORDER = [
        AgeRating.EIGHTEEN_PLUS,
        AgeRating.SIXTEEN_PLUS,
        AgeRating.TWELVE_PLUS,
        AgeRating.SIX_PLUS,
        AgeRating.ZERO_PLUS,
    ]

    def generate_report(
        self,
        screenplay: Screenplay,
        scene_analyses: List[SceneAnalysis],
        processing_time: float
    ) -> AnalysisReport:

        all_violations = []
        for scene_analysis in scene_analyses:
            all_violations.extend(scene_analysis.violations)

        final_rating, confidence = self._determine_final_rating(scene_analyses)

        categories = self._generate_category_analysis(
            all_violations,
            len(screenplay.scenes)
        )

        problematic_scenes = sum(1 for sa in scene_analyses if sa.is_problematic)
        problematic_percentage = (problematic_scenes / len(screenplay.scenes) * 100) if screenplay.scenes else 0

        report_id = str(uuid.uuid4())

        return AnalysisReport(
            screenplay_id=report_id,
            title=screenplay.title,
            total_scenes=len(screenplay.scenes),
            total_pages=screenplay.total_pages,
            final_rating=final_rating,
            confidence=confidence,
            categories=categories,
            scenes=scene_analyses,
            total_violations=len(all_violations),
            problematic_scenes_count=problematic_scenes,
            problematic_scenes_percentage=round(problematic_percentage, 2),
            processing_time_seconds=round(processing_time, 2),
            analyzer_model=settings.MODEL_NAME
        )

    def _determine_final_rating(
        self,
        scene_analyses: List[SceneAnalysis]
    ) -> tuple[AgeRating, float]:


        if not scene_analyses:
            return AgeRating.ZERO_PLUS, 1.0

        has_profanity = any(
            any(v.violation_type == ViolationType.PROFANITY for v in scene.violations)
            for scene in scene_analyses
        )

        if has_profanity:
            return AgeRating.EIGHTEEN_PLUS, 0.95

        highest_rating = AgeRating.ZERO_PLUS

        for scene in scene_analyses:
            scene_rating = scene.suggested_rating

            if self.RATING_ORDER.index(scene_rating) < self.RATING_ORDER.index(highest_rating):
                highest_rating = scene_rating

        rating_counts = defaultdict(int)
        for scene in scene_analyses:
            rating_counts[scene.suggested_rating] += 1

        total_scenes = len(scene_analyses)
        if total_scenes > 0:
            confidence = max(rating_counts.values()) / total_scenes
        else:
            confidence = 1.0

        return highest_rating, round(confidence, 2)

    def _generate_category_analysis(
        self,
        violations: List[ViolationInstance],
        total_scenes: int
    ) -> Dict[ViolationType, CategoryAnalysis]:


        categories = {}

        for violation_type in ViolationType:
            type_violations = [
                v for v in violations
                if v.violation_type == violation_type
            ]

            if not type_violations:
                categories[violation_type] = CategoryAnalysis(
                    category=violation_type,
                    overall_severity=SeverityLevel.NONE,
                    episode_count=0,
                    affected_scenes_count=0,
                    percentage_of_scenes=0.0,
                    instances=[]
                )
                continue

            overall_severity = SeverityLevel.NONE
            for violation in type_violations:
                if violation.severity == SeverityLevel.SEVERE:
                    overall_severity = SeverityLevel.SEVERE
                    break
                elif violation.severity == SeverityLevel.MODERATE and overall_severity != SeverityLevel.SEVERE:
                    overall_severity = SeverityLevel.MODERATE
                elif violation.severity == SeverityLevel.MILD and overall_severity == SeverityLevel.NONE:
                    overall_severity = SeverityLevel.MILD

            affected_scenes = set(v.scene_number for v in type_violations)
            affected_scenes_count = len(affected_scenes)
            percentage = (affected_scenes_count / total_scenes * 100) if total_scenes > 0 else 0

            categories[violation_type] = CategoryAnalysis(
                category=violation_type,
                overall_severity=overall_severity,
                episode_count=len(type_violations),
                affected_scenes_count=affected_scenes_count,
                percentage_of_scenes=round(percentage, 2),
                instances=type_violations
            )

        return categories

    def apply_user_feedback(
        self,
        report: AnalysisReport,
        scene_number: int,
        violation_index: int,
        mark_false_positive: bool
    ) -> AnalysisReport:

        scene_analysis = next(
            (s for s in report.scenes if s.scene_number == scene_number),
            None
        )

        if not scene_analysis or violation_index >= len(scene_analysis.violations):
            return report

        scene_analysis.violations[violation_index].is_false_positive = mark_false_positive

        active_violations = [
            v for scene in report.scenes
            for v in scene.violations
            if not v.is_false_positive
        ]

        report.total_violations = len(active_violations)

        return report