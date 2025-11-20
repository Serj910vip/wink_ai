from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Dict, Optional


class FileModel(BaseModel):
    fileId: str
    name: str
    downloadLink: Optional[str] = None
    uploadedAt: Optional[datetime] = None


class ProjectShort(BaseModel):
    projectId: str
    name: str
    description: Optional[str] = None
    status: str = "active"
    created_at: datetime = Field(default_factory=datetime.utcnow)  
    files: List["FileModel"] = []

# Request/Response схемы
class FileShort(BaseModel):
    fileId: str
    name: str


class ProjectResponse(BaseModel):
    projectId: str
    name: str
    description: Optional[str] = None
    status: str = "active"
    created_at: Optional[datetime] = None
    files: List[FileShort]


class ProjectsListResponse(BaseModel):
    projects: List[ProjectShort]


# Схема для создания проекта
class ProjectUpdateRequest(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None


class ProjectCreated(BaseModel):
    projectId: str
    name: str
    description: Optional[str] = None
    status: str = "active"
    created_at: Optional[str] = None


class ProjectCreateResponse(BaseModel):
    project: ProjectShort


# Схема для детальной информации о проекте
class ProjectDetailResponse(BaseModel):
    projectId: str
    name: str
    description: Optional[str] = None
    status: str = "active"
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    files: List[FileShort]


class ChangeItem(BaseModel):
    lineStartPosition: int
    lineEndPosition: int
    replacementLine: str


class FileDetailResponse(BaseModel):
    # file: dict
    fileId: str
    name: str
    downloadLink: str
    uploadedAt: Optional[str] = None
    changes: List[dict] = []


class FindingItem(BaseModel):
    line: str
    lineStart: int
    lineEnd: int
    recommendationPositive: str
    recommendationNegative: str


class CategoryItem(BaseModel):
    name: str
    ageCategory: str
    find: List[FindingItem]


class ReviewItem(BaseModel):
    fileId: str
    ageCategory: str
    categories: List[CategoryItem]


class AnalysisResultResponse(BaseModel):
    status: str
    review: Optional[dict] = None  


class FileUploadResponse(BaseModel):
    file: dict


class FileChangeComparison(BaseModel):
    position: int
    file1_content: str
    file2_content: str


class FileComparisonResponse(BaseModel):
    changes: List[FileChangeComparison]