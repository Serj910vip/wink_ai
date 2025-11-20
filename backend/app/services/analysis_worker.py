import asyncio
import os
import time
from time import sleep

from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.services.database import db_service
from app.models.database import FileDB, AnalysisResultDB
from app.services.document_parser import DocumentParser
from app.services.screenplay_extractor import ScreenplayExtractor
from app.services.content_analyzer import ContentAnalyzer
from app.services.rating_engine import RatingEngine
from app.services.age_analyzer import AgeCategoryReviewSystem

content_analyzer = ContentAnalyzer(use_ml=True)
rating_engine = RatingEngine()


# Глобальный экземпляр анализатора
age_analyzer = None

def get_analyzer():
    """Получение экземпляра анализатора (синглтон)"""
    global age_analyzer
    if age_analyzer is None:
        age_analyzer = AgeCategoryReviewSystem()
    return age_analyzer


def process_file_analysis(project_id: str, file_id: str):
    """
    Гибридный подход с использованием вашей db_service
    """

    from app.services.database import DatabaseService
    from app.models.database import FileDB
    from datetime import datetime
    import os
    
    db_service = DatabaseService()
    db = db_service.SessionLocal()  # Вызываем SessionLocal как метод


    try:
        print(f"🔍 Начинаем AI анализ файла {file_id}...")
        
        # 1. Используем вашу функцию для начального сохранения
        db_service.save_analysis_result(db, file_id, None, "review")
        
        # 2. Получаем файл
        file = db.query(FileDB).filter(FileDB.fileId == file_id, FileDB.project_id == project_id).first()
        if not file:
            print(f"❌ Файл {file_id} не найден")
            return

        # 3. Получаем путь к файлу
        file_path = get_file_path(file, project_id, file_id)
        if not file_path or not os.path.exists(file_path):
            print(f"❌ Файл не найден: {file_path}")
            db_service.save_analysis_result(db, file_id, None, "error")
            return
        
        print(f"✅ Файл для анализа: {file_path}")

        # 4. Запускаем AI анализ
        analyzer = get_analyzer()
        analysis_result = analyzer.analyze_document(file_path)

        print(f"📊 Результат AI анализа: {analysis_result}")

        
        # 5. Сохраняем через вашу службу или напрямую
        if analysis_result:
            success = db_service.save_analysis_result(
                db, 
                file_id, 
                analysis_result, 
                "done"
            )
            
            if success:
                print(f"✅ AI анализ завершен для {file_id}")
                print(f"🎯 Возрастная категория: {analysis_result.get('ageCategory', 'N/A')}")
            else:
                print(f"⚠️ Не удалось сохранить результат через db_service")
        else:
            db_service.save_analysis_result(db, file_id, None, "error")
            print(f"❌ AI анализ не вернул результатов")

    except Exception as e:
        print(f"❌ Ошибка в AI анализе: {e}")
        import traceback
        traceback.print_exc()
        try:
            db_service.save_analysis_result(db, file_id, None, "error")
        except:
            pass  # Уже залогировано
    finally:
        db.close()

# def get_file_path(file: FileDB, project_id: str = None, file_id: str = None) -> str:
#     """
#     Получение пути к физическому файлу
#     Адаптируйте под вашу структуру хранения файлов
#     """
#     # Вариант 1: если путь хранится в file.filePath
#     if hasattr(file, 'filePath') and file.filePath:
#         return file.filePath
    
#     # Вариант 2: если путь формируется динамически
#     elif hasattr(file, 'name') and file.name:
#         uploads_dir = "uploads"  # ваша директория для загрузок
#         return os.path.join(uploads_dir, project_id, file_id, file.name)
    
#     # Вариант 3: если файл хранится в БД как BLOB (редко для DOCX)
#     else:
#         return None
def get_file_path(file: FileDB, project_id: str = None, file_id: str = None) -> str:
    """
    Поиск существующего файла в папке uploads
    Использует логику из get_file_content
    """
    import os
    from app.config import settings
    
    # ✅ Используем те же пути что и в get_file_content
    upload_dir = settings.UPLOAD_DIR
    possible_paths = [
        os.path.join(upload_dir, file.fileId, file.name),  # uploads/fileId/filename
        os.path.join(upload_dir, file.name),               # uploads/filename
        os.path.join(upload_dir, f"{file.fileId}_{file.name}"),  # uploads/fileId_filename
        # ✅ Дополнительные пути для совместимости
        os.path.join(upload_dir, project_id or "", file.fileId, file.name),  # uploads/project_id/fileId/filename
        os.path.join(upload_dir, project_id or "", file.name),               # uploads/project_id/filename
    ]
    
    print(f"🔍 Поиск файла {file.name} (fileId: {file.fileId}) в uploads...")
    
    for file_path in possible_paths:
        if os.path.exists(file_path):
            print(f"✅ Файл найден: {file_path}")
            return file_path
        else:
            print(f"   ⚠️ Не найден: {file_path}")
    
    # ❌ Файл не найден
    print(f"❌ Файл не найден в папке {upload_dir}")
    return None

async def get_file_content(file: FileDB) -> str:
    """
    Загрузка содержимого файла (если нужно для других целей)
    """
    try:
        file_path = get_file_path(file)
        if file_path and os.path.exists(file_path):
            # Для текстовых файлов
            if file_path.endswith('.txt'):
                with open(file_path, 'r', encoding='utf-8') as f:
                    return f.read()
            # Для DOCX файлов используем наш анализатор
            elif file_path.endswith('.docx'):
                # Контент будет извлечен в анализаторе
                return "DOCX file - content will be processed by analyzer"
        return None
    except Exception as e:
        print(f"❌ Ошибка при загрузке содержимого файла: {e}")
        return None




# async def process_file_analysis(project_id: str, file_id: str):
#     """
#     Фоновая обработка анализа файла с реальным AI
#     """
#     db = SessionLocal()
#     try:
#         await db_service.save_analysis_result(db, file_id, None, "review")
#         print(f"Starting AI analysis for file {file_id} in project {project_id}")

#         # 1. Получаем файл из базы
#         file = db.query(FileDB).filter(FileDB.fileId == file_id).first()
#         if not file:
#             print(f"File {file_id} not found")
#             return

#         # 2. Загружаем содержимое файла
#         file_content = await get_file_content(file)
#         if not file_content:
#             print(f"Could not get content for file {file_id}")
#             return

#         # 3. Запускаем AI анализ
#         analysis_result = await run_ai_analysis(file_content, file.name)
        
#         # 4. Сохраняем результат в базу
#         success = await db_service.save_analysis_result(db, file_id, analysis_result, "done")
        
#         if success:
#             print(f"AI analysis completed successfully for file {file_id}")
#         else:
#             print(f"Failed to save analysis result for file {file_id}")

#     except Exception as e:
#         print(f"Error in AI analysis for file {file_id}: {e}")
#         # Обновляем статус на "error"
#         try:
#             analysis = db.query(AnalysisResultDB).filter(AnalysisResultDB.file_id == file_id).first()
#             if analysis:
#                 analysis.status = "error"
#                 db.commit()
#         except Exception as inner_e:
#             print(f"Error updating status to error: {inner_e}")
#     finally:
#         db.close()


async def get_file_content(file: FileDB) -> bytes:
    """
    Получаем содержимое файла
    """
    try:
        from app.config import settings
        import os

        # Ищем файл в директории uploads
        upload_dir = settings.UPLOAD_DIR
        possible_paths = [
            os.path.join(upload_dir, file.fileId, file.name),
            os.path.join(upload_dir, file.name),
            os.path.join(upload_dir, f"{file.fileId}_{file.name}")
        ]

        for file_path in possible_paths:
            if os.path.exists(file_path):
                with open(file_path, 'rb') as f:
                    return f.read()

        print(f"File not found on disk: {file.name}")
        return None

    except Exception as e:
        print(f"Error reading file {file.name}: {e}")
        return None


async def run_ai_analysis(file_content: bytes, filename: str) -> dict:
    """
    Запуск полного AI анализа используя ваши существующие сервисы
    """
    try:
        start_time = time.time()

        # 1. Парсинг документа
        print("📄 Parsing document...")
        text, lines_with_info, total_pages = DocumentParser.parse_document(
            file_content,
            filename
        )

        # 2. Извлечение структуры сценария
        print("🎭 Extracting screenplay structure...")
        screenplay = ScreenplayExtractor.extract_screenplay(lines_with_info, total_pages)

        # 3. Анализ контента
        print(f"🔍 Analyzing {len(screenplay.scenes)} scenes...")
        scene_analyses = content_analyzer.analyze_screenplay(screenplay)

        # 4. Генерация отчета
        print("📊 Generating final report...")
        processing_time = time.time() - start_time
        report = rating_engine.generate_report(
            screenplay,
            scene_analyses,
            processing_time
        )

        # 5. Преобразуем в формат для сохранения в базу
        return convert_report_to_schema(report)

    except Exception as e:
        print(f"❌ AI analysis error: {e}")
        # Возвращаем заглушку в случае ошибки
        return get_fallback_result()


def convert_report_to_schema(report) -> dict:
    """
    Конвертирует отчет из ваших сервисов в схему для базы данных
    """
    try:
        categories = []

        # Обрабатываем категории из отчета
        for category_name, category_analysis in report.categories.items():
            findings = []

            # Собираем находки для этой категории из всех сцен
            for scene in report.scenes:
                for violation in getattr(scene, 'violations', []):
                    if getattr(violation, 'category', '') == category_name:
                        findings.append({
                            "line": getattr(violation, 'description', getattr(violation, 'text', '')),
                            "lineStart": getattr(violation, 'line_start', getattr(scene, 'scene_start_line', 0)),
                            "lineEnd": getattr(violation, 'line_end', getattr(scene, 'scene_end_line', 0)),
                            "recommendationPositive": getattr(violation, 'recommendation', "Изменить формулировку"),
                            "recommendationNegative": "Убрать или переработать контент"
                        })

            categories.append({
                "name": category_name,
                "ageCategory": getattr(category_analysis, 'overall_severity', "16+"),
                "find": findings
            })

        return {
            "ageCategory": getattr(report, 'final_rating', "18+"),
            "categories": categories
        }

    except Exception as e:
        print(f"Error converting report: {e}")
        return get_fallback_result()


def get_fallback_result() -> dict:
    """
    Возвращает резервный результат если AI анализ не сработал
    """
    return {
        "ageCategory": "16+",
        "categories": [
            {
                "name": "General",
                "ageCategory": "16+",
                "find": [
                    {
                        "line": "Требуется ручная проверка контента",
                        "lineStart": 0,
                        "lineEnd": 0,
                        "recommendationPositive": "Проверить сценарий вручную",
                        "recommendationNegative": "AI анализ временно недоступен"
                    }
                ]
            }
        ]
    }
