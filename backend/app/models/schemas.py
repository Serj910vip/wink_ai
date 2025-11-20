import time
import uuid
from pathlib import Path
from typing import Dict, List, Optional
from pydantic import BaseModel
from datetime import datetime

# Pydantic модели согласно структуре из диаграммы
class FileModel(BaseModel):
    fileId: str
    name: str
    downloadLink: Optional[str] = None
    uploadedAt: Optional[datetime] = None
    changes: Optional[List[dict]] = None

class ProjectModel(BaseModel):
    projectId: str
    files: List[FileModel]

class ProjectsListResponse(BaseModel):
    projects: List[ProjectModel]

class FileUploadResponse(BaseModel):
    file: dict

class ProjectCreateResponse(BaseModel):
    project: dict

class ChangeModel(BaseModel):
    lineStartPosition: int
    lineEndPosition: int
    replacementLine: str

class FileDetailResponse(BaseModel):
    file: FileModel

class AnalysisResultResponse(BaseModel):
    result: dict