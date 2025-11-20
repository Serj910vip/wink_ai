from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum


class SceneType(str, Enum):
    INT = "INT"
    EXT = "EXT"
    INT_EXT = "INT/EXT"
    UNKNOWN = "UNKNOWN"


class Dialogue(BaseModel):
    character: Optional[str] = None
    text: str
    parenthetical: Optional[str] = None
    line_number: int


class Scene(BaseModel):
    scene_number: int
    scene_type: SceneType = SceneType.UNKNOWN
    location: Optional[str] = None
    time_of_day: Optional[str] = None
    heading: str
    action: List[str] = Field(default_factory=list)
    dialogues: List[Dialogue] = Field(default_factory=list)
    start_page: int
    end_page: int
    start_line: int
    end_line: int


class Screenplay(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    scenes: List[Scene]
    total_pages: int
    encoding: str = "utf-8"