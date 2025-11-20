from sqlalchemy import create_engine, Column, String, Integer, DateTime, Text, JSON, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel

Base = declarative_base()

class ProjectDB(Base):
    __tablename__ = "projects"

    projectId = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(Text)
    status = Column(String, default="active")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Связь с файлами
    files = relationship("FileDB", back_populates="project", cascade="all, delete-orphan")


class FileDB(Base):
    __tablename__ = "files"

    fileId = Column(String, primary_key=True)

    project_id = Column(String, ForeignKey("projects.projectId"))
    name = Column(String)
    downloadLink = Column(String)
    uploadedAt = Column(DateTime, default=datetime.utcnow)

    # Связь с проектом
    project = relationship("ProjectDB", back_populates="files")
    # Связь с изменениями
    changes = relationship("FileChangeDB", back_populates="file", cascade="all, delete-orphan")
    # Связь с результатами анализа
    analysis_results = relationship("AnalysisResultDB", back_populates="file", uselist=False)


class FileChangeDB(Base):
    __tablename__ = "file_changes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    file_id = Column(String, ForeignKey("files.fileId"))
    lineStartPosition = Column(Integer)
    lineEndPosition = Column(Integer)
    replacementLine = Column(Text)

    file = relationship("FileDB", back_populates="changes")


# class AnalysisResultDB(Base):
#     __tablename__ = "analysis_results"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     file_id = Column(String, ForeignKey("files.fileId"), nullable=False)
#     status = Column(String)  # 'empty', 'review', 'done'
#     ageCategory = Column(String)
#     created_at = Column(DateTime, default=datetime.utcnow)
#     updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

#     file = relationship("FileDB", back_populates="analysis_results")
#     categories = relationship("AnalysisCategoryDB", back_populates="analysis_result", cascade="all, delete-orphan")

class AnalysisResultDB(Base):
    __tablename__ = "analysis_results"

    id = Column(Integer, primary_key=True, autoincrement=True)
    file_id = Column(String, ForeignKey("files.fileId"), nullable=False)
    status = Column(String)  # 'pending', 'in_progress', 'completed', 'failed'
    ageCategory = Column(String)  # '0+', '6+', '12+', '16+', '18+'
    
    # Новые поля для хранения данных анализа
    categories_json = Column(Text)  # JSON строка с категориями из анализа
    analysis_data = Column(Text)    # Полные данные анализа в JSON формате
    analysis_summary = Column(Text) # Сводка анализа
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    file = relationship("FileDB", back_populates="analysis_results")
    categories = relationship("AnalysisCategoryDB", back_populates="analysis_result", cascade="all, delete-orphan")

    def to_dict(self):
        """Конвертация в словарь для API response"""
        return {
            "id": self.id,
            "file_id": self.file_id,
            "status": self.status,
            "ageCategory": self.ageCategory,
            "categories": json.loads(self.categories_json) if self.categories_json else [],
            "analysis_data": json.loads(self.analysis_data) if self.analysis_data else None,
            "analysis_summary": json.loads(self.analysis_summary) if self.analysis_summary else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }

class AnalysisCategoryDB(Base):
    __tablename__ = "analysis_categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    analysis_id = Column(Integer, ForeignKey("analysis_results.id"))
    name = Column(String)
    ageCategory = Column(String)

    analysis_result = relationship("AnalysisResultDB", back_populates="categories")
    findings = relationship("AnalysisFindingDB", back_populates="category", cascade="all, delete-orphan")


class AnalysisFindingDB(Base):
    __tablename__ = "analysis_findings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    category_id = Column(Integer, ForeignKey("analysis_categories.id"))
    line = Column(Text)
    lineStart = Column(Integer)
    lineEnd = Column(Integer)
    recommendationPositive = Column(Text)
    recommendationNegative = Column(Text)

    category = relationship("AnalysisCategoryDB", back_populates="findings")