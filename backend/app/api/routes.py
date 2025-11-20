import threading
import time
import uuid
import os
from pathlib import Path
from typing import Dict, List, Optional

from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks, Depends, Response
from pydantic import BaseModel
from datetime import datetime
import logging
from sqlalchemy.orm import Session

from app.services.database import *
from app.core.database import get_db
from app.services.database import db_service
from app.models.database import *
from app.services.analysis_worker import process_file_analysis

from app.models.schemas import *

from app.services.age_analyzer import AgeCategoryReviewSystem

# Import analysis components
from app.services.document_parser import DocumentParser
from app.services.screenplay_extractor import ScreenplayExtractor
from app.services.content_analyzer import ContentAnalyzer
from app.services.rating_engine import RatingEngine
from app.models.projects_models import *

logger = logging.getLogger(__name__)

router = APIRouter()

# Глобальный экземпляр анализатора
_age_analyzer = None

def get_analyzer():
    """Получение экземпляра анализатора (синглтон)"""
    global age_analyzer
    if age_analyzer is None:
        age_analyzer = AgeCategoryReviewSystem()
    return age_analyzer


@router.get("/projects", response_model=ProjectsListResponse)
async def get_projects(db: Session = Depends(get_db)):
    
    #Получение списка проектов
    try:
        result = await db_service.get_all_projects(db)
        return result
    except HTTPException:
        raise
    except Exception as e:
        print(f"Ошибка при получении списка проектов: {str(e)}")

        #Возвращаем сообщение пользователю
        raise HTTPException(
            status_code=500,
            detail="Внутрення ошибка сервера при получении списка проектов"
        )


@router.post("/projects/{name}", response_model=ProjectCreateResponse)
async def create_project(
    name: str,
    description: Optional[str] = None,
    status: str = "active", 
    db: Session = Depends(get_db)
):
   
    #Создание проекта
    try:
        result = await db_service.create_project(
            db, 
            name=name,
            description = description,
            status = status)
        return result
    
    except Exception as e:
        print(f"Ошибка: {e}") 
         
        raise HTTPException(
            status_code=500, 
            detail="Внутрення ошибка сервера при создании проекта, попробуйте позже")


@router.get("/projects/{project_id}", response_model=ProjectDetailResponse)
async def get_project_detail(
    project_id: str, 
    db: Session = Depends(get_db)
    ):
    
    #Получение детальной информации о проекте
    try:
        project = await db_service.get_project_detail(db, project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Проект не найден")
        return project
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"Ошибка при получении проекта {project_id} : {e}")  
        raise HTTPException(
            status_code=500, 
            detail="Внутрення ошибка сервера при получении проекта, попробуйте позже")


@router.put("/projects/{project_id}", response_model=ProjectShort)
async def update_project(
    project_id: str,
    project_data: ProjectUpdateRequest,  
    db: Session = Depends(get_db)
):
    
    #Обновление информации о проекте
    try: 
        updated_project = await db_service.update_project(
            db,
            project_id=project_id,
            name=project_data.name,
            description=project_data.description,
            status=project_data.status
        )
        if not updated_project:
            raise HTTPException(status_code=404, detail="Проект не найден")
        return updated_project
    
    except Exception as e:
        print(f"Ошибка обновления проекта: {e}")
        raise HTTPException(status_code=500, detail="Ошибка обновления проекта, попробуйте позже")


@router.post("/projects/{project_id}/files/upload", response_model=FileUploadResponse)
async def upload_file(
    project_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
 
    #Загрузка файла
    # Проверяем формат файла
    try:
        file_ext = Path(file.filename).suffix.lower()
        supported_formats = ['.pdf', '.docx', '.doc']
        if file_ext not in supported_formats:
            raise HTTPException(
                status_code=400,
                detail=f"Неподдерживаемый формат файла. Поддерживается: {supported_formats}"
            )
        
        # Сохраняем файл на диск
        file_id = await save_uploaded_file(file)
        if not file_id:
            raise HTTPException(status_code=500, detail="Ошибка сохранения файла")
        
        # Создаем запись в базе
        download_link = f"http://localhost/files/{project_id}/{file.filename}"
        result = await db_service.upload_file(db, project_id, file_id, file.filename, download_link)
        
        return result
    
    except HTTPException:
        raise
        
    except Exception as e:
        print(f"Ошибка при загрузке файла в проект {project_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail="Внутренняя ошибка сервера при загрузке файла"
        )


@router.get("/projects/{project_id}/files")
async def get_project_files(project_id: str, db: Session = Depends(get_db)):
    
    #Получение всех файлов проекта
    try:
        project = db.query(ProjectDB).filter(ProjectDB.projectId == project_id).first()

        if not project:
            raise HTTPException(status_code=404, detail="Проект не найден")
        return {"Файлы": project.files}

    except HTTPException:
        raise
        
    except Exception as e:
        print(f"Ошибка при получении файлов проекта {project_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail="Внутренняя ошибка сервера при получении файлов"
        )

async def save_uploaded_file(file: UploadFile) -> str:
    
    #Сохраняет загруженный файл на диск и возвращает file_id
    try:
        from app.config import settings
        import os
        import uuid
        
        # Создаем директорию если нужно
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        
        # Генерируем file_id
        file_id = str(uuid.uuid4())
        
        # Сохраняем файл
        file_path = os.path.join(settings.UPLOAD_DIR, f"{file_id}_{file.filename}")
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
            
        return file_id
        
    except Exception as e:
        print(f"Ошибка сохранения файла {file.filename}: {e}")
        return None


@router.get("/projects/{project_id}/files/{file_id}/download")
async def download_file(
    project_id: str, 
    file_id: str, 
    db: Session = Depends(get_db)
):
    
    #Скачивание файла в бинарном виде с оригинальным названием
    #Находим файл в базе
    try:
        file_record = db.query(FileDB).filter(
            FileDB.fileId == file_id,
            FileDB.project_id == project_id
        ).first()
        
        if not file_record:
            raise HTTPException(status_code=404, detail="Файл не найден")
        
        #Формируем путь к файлу на диске
        file_path = os.path.join(settings.UPLOAD_DIR, f"{file_id}_{file_record.name}")
        
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="Файл не найден на сервере")
        
        #Определяем MIME type по расширению
        mime_types = {
            '.pdf': 'application/pdf',
            '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            '.doc': 'application/msword',
        }
        
        file_ext = os.path.splitext(file_record.name)[1].lower()
        media_type = mime_types.get(file_ext, 'application/octet-stream')
        
        #Читаем файл в бинарном режиме
        with open(file_path, 'rb') as file:
            file_content = file.read()
        
        #Универсальное кодирование имени файла (работает с кириллицей и латиницей)
        import urllib.parse
        filename = file_record.name
        encoded_filename = urllib.parse.quote(filename, encoding='utf-8')
        
        # Двойной заголовок для совместимости со всеми браузерами
        content_disposition = f"attachment; filename=\"{encoded_filename}\"; filename*=UTF-8''{encoded_filename}"
        
        #Возвращаем чистый бинарный ответ
        return Response(
            content=file_content,
            media_type=media_type,
            headers={
                'Content-Disposition': content_disposition,
                'Content-Length': str(len(file_content)),
                'Cache-Control': 'no-cache'
            }
        )
    except HTTPException:
        raise
        
    except Exception as e:
        print(f"Ошибка при скачивании файла {file_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail="Внутренняя ошибка сервера при скачивании файла"
        )


@router.get("/projects/{project_id}/changes/file/{file_id1}/compare/file/{file_id2}")
async def compare_files_changes_dynamic(
    project_id: str,
    file_id1: str,
    file_id2: str,
    db: Session = Depends(get_db)
):
    
    #Сравнение изменений между двумя файлами с динамическими ключами в ответе
    #Проверяем существование файлов
    try:
        file1 = db.query(FileDB).filter(
            FileDB.fileId == file_id1,
            FileDB.project_id == project_id
        ).first()
        
        file2 = db.query(FileDB).filter(
            FileDB.fileId == file_id2,
            FileDB.project_id == project_id
        ).first()
        
        if not file1 or not file2:
            raise HTTPException(
                status_code=404, 
                detail="Один или оба файла не найдены в проекте"
            )
        
        #Получаем изменения
        changes1 = db.query(FileChangeDB).filter(FileChangeDB.file_id == file_id1).all()
        changes2 = db.query(FileChangeDB).filter(FileChangeDB.file_id == file_id2).all()
        
        #Создаем словари для быстрого доступа
        changes_dict1 = {change.lineStartPosition: change for change in changes1}
        changes_dict2 = {change.lineStartPosition: change for change in changes2}
        
        #Находим все уникальные позиции
        all_positions = set(changes_dict1.keys()) | set(changes_dict2.keys())
        
        #Формируем результат с динамическими ключами
        comparison_changes = []
        
        for position in sorted(all_positions):
            change1 = changes_dict1.get(position)
            change2 = changes_dict2.get(position)
            
            change_item = {
                "position": position,
                file_id1: change1.replacementLine if change1 else "",
                file_id2: change2.replacementLine if change2 else ""
            }
            
            comparison_changes.append(change_item)
        
        return {"changes": comparison_changes}
    
    except HTTPException:
        raise
        
    except Exception as e:
        print(f"Ошибка при сравнении файлов {file_id1} и {file_id2}: {e}")
        raise HTTPException(
            status_code=500,
            detail="Внутренняя ошибка сервера при сравнении файлов"
        )


@router.get("/projects/{project_id}/files/{file_id}", response_model=FileDetailResponse)
async def get_project_file(project_id: str, file_id: str, db: Session = Depends(get_db)):
   
    #Получение файла проекта
    try:
        result = await db_service.get_file_details(db, project_id, file_id)
        if not result:
            raise HTTPException(status_code=404, detail="Файл не найден")
        return result
    
    except HTTPException:
        raise
        
    except Exception as e:
        print(f"Ошибка при получении файла {file_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail="Внутренняя ошибка сервера при получении файла"
        )

#############



@router.post("/projects/{project_id}/files/{file_id}/review")
async def analyze_file(
    project_id: str, 
    file_id: str, 
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Запуск AI анализа файла на возрастные категории
    """
    try:
        # Проверить существование файла в БД
        file = db.query(FileDB).filter(FileDB.fileId == file_id, FileDB.project_id == project_id).first()
        if not file:
            raise HTTPException(status_code=404, detail="Файл не найден")
        
        # Проверить существование физического файла
        # if not hasattr(file, 'filePath') or not file.filePath or not os.path.exists(file.filePath):
        #     raise HTTPException(status_code=404, detail="Физический файл не найден")
        
        # Создать или найти запись анализа
        analysis = db.query(AnalysisResultDB).filter(AnalysisResultDB.file_id == file_id).first()
        if not analysis:
            analysis = AnalysisResultDB(
                file_id=file_id,
                status="pending",
                ageCategory=None,
                # categories=None,
                # analysis_data=None,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            db.add(analysis)
        else:
            # Если анализ уже был, перезапускаем его
            analysis.status = "pending"
            # analysis.ageCategory = None
            # analysis.categories = None
            # analysis.analysis_data = None
            analysis.updated_at = datetime.utcnow()

        db.commit()
        db.refresh(analysis)

        # Запускаем AI анализ в фоне
        thread = threading.Thread(target=process_file_analysis, args=(project_id, file_id))
        thread.start()

        return {
            "fileId": file_id,
            "projectId": project_id,
            "status": "analysis_started",
            "message": "AI анализ возрастных категорий запущен в фоновом режиме",
            "analysisId": analysis.id  # если у вашей модели есть ID
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Ошибка при запуске анализа файла {file_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail="Внутренняя ошибка сервера при запуске анализа"
        )

@router.get("/projects/{project_id}/files/{file_id}/review/status")
async def get_analysis_status(
    project_id: str,
    file_id: str,
    db: Session = Depends(get_db)
):
    """
    Получение статуса анализа файла
    """
    try:
        analysis = db.query(AnalysisResultDB).filter(AnalysisResultDB.file_id == file_id).first()
        if not analysis:
            raise HTTPException(status_code=404, detail="Анализ не найден")
        
        result = {
            "fileId": file_id,
            "status": analysis.status,
            "ageCategory": analysis.ageCategory,
            "updatedAt": analysis.updated_at.isoformat() if analysis.updated_at else None
        }
        
        # Если анализ завершен, добавляем категории
        if analysis.status == "completed" and analysis.categories:
            try:
                result["categories"] = json.loads(analysis.categories)
                result["fullAnalysis"] = json.loads(analysis.analysis_data) if analysis.analysis_data else None
            except json.JSONDecodeError:
                result["categories"] = []
                
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Ошибка при получении статуса анализа {file_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail="Внутренняя ошибка сервера при получении статуса анализа"
        )

@router.get("/projects/{project_id}/files/{file_id}/review/result")
async def get_analysis_result(
    project_id: str,
    file_id: str,
    db: Session = Depends(get_db)
):
    """
    Получение полных результатов анализа
    """
    try:
        analysis = db.query(AnalysisResultDB).filter(AnalysisResultDB.file_id == file_id).first()
        if not analysis:
            raise HTTPException(status_code=404, detail="Анализ не найден")
        
        if analysis.status == "empty":
            return json.loads('{"status": "empty"}')

        if analysis.status == "review":
            return json.loads('{"status": "review"}')
        
        if not analysis.analysis_data:
            raise HTTPException(status_code=404, detail="Данные анализа не найдены")
        
        try:
            resultReview = json.loads(analysis.analysis_data)['review']
            result = {'status': 'done', 'review': resultReview}
            return json.loads(json.dumps(result))
        except json.JSONDecodeError:
            raise HTTPException(status_code=500, detail="Ошибка при чтении данных анализа")
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Ошибка при получении результатов анализа {file_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail="Внутренняя ошибка сервера при получении результатов анализа"
        )

###############




# @router.post("/projects/{project_id}/files/{file_id}/review")
# async def analyze_file(
#     project_id: str, 
#     file_id: str, 
#     background_tasks: BackgroundTasks,
#     db: Session = Depends(get_db)
#     ):
    
#     #Проверить существование файла
#     try:
#         file = db.query(FileDB).filter(FileDB.fileId == file_id, FileDB.project_id == project_id).first()
#         if not file:
#             raise HTTPException(status_code=404, detail="Файл не найден")
        
#         #Создать или найти запись анализа с file_id
#         analysis = db.query(AnalysisResultDB).filter(AnalysisResultDB.file_id == file_id).first()
#         if not analysis:
#             analysis = AnalysisResultDB(
#                 file_id=file_id,
#                 status="pending",  # или "in_progress"
#                 ageCategory=None,
#                 created_at=datetime.utcnow(),
#                 updated_at=datetime.utcnow()
#             )
#             db.add(analysis)
#         else:
#             analysis.status = "pending"
#             analysis.updated_at = datetime.utcnow()

#         db.commit()
#         db.refresh(analysis)

#         #Запускаем AI анализ в фоне
#         background_tasks.add_task(process_file_analysis, project_id, file_id)

#         return {
#             "fileId": file_id,
#             "status": "analysis_started",
#             "message": "AI анализ запущен в фоновом режиме"
#         }
        
    
#     except HTTPException:
#         raise
        
#     except Exception as e:
#         print(f"Ошибка при запуске анализа файла {file_id}: {e}")
#         raise HTTPException(
#             status_code=500,
#             detail="Внутренняя ошибка сервера при запуске анализа"
#         )


# @router.get("/projects/{project_id}/files/{file_id}/review/result", response_model=AnalysisResultResponse)
# async def get_analysis_result(
#     project_id: str, 
#     file_id: str, 
#     db: Session = Depends(get_db)
#     ):

#     #Получение результатов анализа файла (AI)
#     try:
#         result = await db_service.get_analysis_result(db, project_id, file_id)
#         return result

#     except HTTPException:
#         raise
        
#     except Exception as e:
#         print(f"Ошибка при получении результатов анализа файла {file_id}: {e}")
#         raise HTTPException(
#             status_code=500,
#             detail="Внутренняя ошибка сервера при получении результатов анализа"
#         )


@router.delete("/projects/{project_id}")
async def delete_project(project_id: str, db: Session = Depends(get_db)):
   
    #Удаление проекта
    try:
        succes = await db_service.delete_project(db, project_id)
        if not succes:
            raise HTTPException(status_code=404, detail="Проект не найден")
        return {"message" : "Проект удалён успешно"}

    except HTTPException:
        raise
        
    except Exception as e:
        print(f"Ошибка при удалении проекта {project_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail="Внутренняя ошибка сервера при удалении проекта"
        )
   

@router.delete("/projects/{project_id}/files/{file_id}")
async def delete_file(project_id: str, file_id: str, db: Session = Depends(get_db)):

    #Реализация даление файла из проекта
    try:
        file = db.query(FileDB).filter(
            FileDB.fileId == file_id,
            FileDB.project_id == project_id
            ).first()
        
        if not file:
            raise HTTPException(status_code=404, detail="Файл не найден")
        
        db.delete(file)
        db.commit()
        return {"message" : "Файл удалён успешно"}
  
    except HTTPException:
        raise
        
    except Exception as e:
        print(f"Ошибка при удалении файла {file_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail="Внутренняя ошибка сервера при удалении файла"
        )