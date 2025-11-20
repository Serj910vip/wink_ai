import re
from typing import List, Tuple, Optional
from app.models.screenplay import Screenplay, Scene, Dialogue, SceneType


class ScreenplayExtractor:

    SCENE_HEADING_PATTERN = re.compile(
        r'^(ИНТ\.|ИНТЕРЬЕР|INT\.|EXT\.|EXTERIOR|ЭКС\.|ИНТ/ЭКС|INT/EXT)[\.\s]+(.+?)(?:\s*[-–—]\s*(.+?))?$',
        re.IGNORECASE
    )

    CHARACTER_PATTERN = re.compile(r'^[А-ЯЁA-Z\s]{2,}$')

    PARENTHETICAL_PATTERN = re.compile(r'^\((.+?)\)$')

    @staticmethod
    def is_scene_heading(line: str) -> bool:
        return bool(ScreenplayExtractor.SCENE_HEADING_PATTERN.match(line.strip()))

    @staticmethod
    def is_character_name(line: str) -> bool:
        line = line.strip()
        return (
            bool(ScreenplayExtractor.CHARACTER_PATTERN.match(line)) and
            len(line) < 50 and
            not ScreenplayExtractor.is_scene_heading(line)
        )

    @staticmethod
    def is_parenthetical(line: str) -> bool:
        return bool(ScreenplayExtractor.PARENTHETICAL_PATTERN.match(line.strip()))

    @staticmethod
    def parse_scene_heading(heading: str) -> Tuple[SceneType, Optional[str], Optional[str]]:

        match = ScreenplayExtractor.SCENE_HEADING_PATTERN.match(heading.strip())
        if not match:
            return SceneType.UNKNOWN, None, None

        scene_type_str = match.group(1).upper()
        location = match.group(2).strip() if match.group(2) else None
        time_of_day = match.group(3).strip() if match.group(3) else None


        if 'INT' in scene_type_str or 'ИНТ' in scene_type_str:
            if 'EXT' in scene_type_str or 'ЭКС' in scene_type_str:
                scene_type = SceneType.INT_EXT
            else:
                scene_type = SceneType.INT
        elif 'EXT' in scene_type_str or 'ЭКС' in scene_type_str:
            scene_type = SceneType.EXT
        else:
            scene_type = SceneType.UNKNOWN

        return scene_type, location, time_of_day

    @classmethod
    def extract_screenplay(
        cls,
        lines_with_info: List[Tuple[str, int]],
        total_pages: int
    ) -> Screenplay:

        scenes: List[Scene] = []
        current_scene: Optional[Scene] = None
        current_character: Optional[str] = None
        current_parenthetical: Optional[str] = None
        scene_counter = 0

        for line_num, (line, page_num) in enumerate(lines_with_info, start=1):
            line = line.strip()
            if not line:
                continue


            if cls.is_scene_heading(line):

                if current_scene:
                    current_scene.end_page = page_num
                    current_scene.end_line = line_num - 1
                    scenes.append(current_scene)


                scene_counter += 1
                scene_type, location, time_of_day = cls.parse_scene_heading(line)

                current_scene = Scene(
                    scene_number=scene_counter,
                    scene_type=scene_type,
                    location=location,
                    time_of_day=time_of_day,
                    heading=line,
                    action=[],
                    dialogues=[],
                    start_page=page_num,
                    end_page=page_num,
                    start_line=line_num,
                    end_line=line_num
                )
                current_character = None
                current_parenthetical = None
                continue

            if current_scene is None:
                scene_counter += 1
                current_scene = Scene(
                    scene_number=scene_counter,
                    scene_type=SceneType.UNKNOWN,
                    location="UNKNOWN",
                    time_of_day=None,
                    heading="SCENE 1",
                    action=[],
                    dialogues=[],
                    start_page=page_num,
                    end_page=page_num,
                    start_line=line_num,
                    end_line=line_num
                )

            if cls.is_character_name(line):
                current_character = line
                current_parenthetical = None
                continue

            if cls.is_parenthetical(line):
                current_parenthetical = line[1:-1]
                continue

            if current_character:
                dialogue = Dialogue(
                    character=current_character,
                    text=line,
                    parenthetical=current_parenthetical,
                    line_number=line_num
                )
                current_scene.dialogues.append(dialogue)
                current_parenthetical = None
            else:
                current_scene.action.append(line)

        if current_scene:
            current_scene.end_page = lines_with_info[-1][1] if lines_with_info else 1
            current_scene.end_line = len(lines_with_info)
            scenes.append(current_scene)

        title = None
        if lines_with_info:
            first_lines = [line for line, _ in lines_with_info[:10]]
            for line in first_lines:
                if line.isupper() and len(line) < 100 and not cls.is_scene_heading(line):
                    title = line
                    break

        return Screenplay(
            title=title,
            author=None,
            scenes=scenes,
            total_pages=total_pages,
            encoding="utf-8"
        )