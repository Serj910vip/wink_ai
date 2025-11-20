from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from app.api.routes import *
from app.config import settings
from app.models.database import *
from app.models.projects_models import *
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
import uuid
import os
import json

class DatabaseService:
    def __init__(self):
        self.engine = create_engine(f"sqlite:///{settings.DATABASE}")
        Base.metadata.create_all(self.engine)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)

    def get_db(self):
        db = self.SessionLocal()
        try:
            yield db
        finally:
            db.close()


    # Проекты
    async def get_all_projects(self, db):
        try: 
            projects = db.query(ProjectDB).all()

            result = []
            for project in projects:
                # Получаем файлы для текущего проекта
                project_files = db.query(FileDB).filter(FileDB.project_id == project.projectId).all()

                # Преобразуем FileDB в FileModel
                files_list = []
                for file in project_files:
                    files_list.append(FileModel(
                        fileId=file.fileId,
                        name=file.name,
                        downloadLink=file.downloadLink,
                        uploadedAt=file.uploadedAt
                    ))

                result.append(ProjectShort(
                    projectId=project.projectId,
                    name=project.name,
                    description=project.description,
                    status=project.status,
                    created_at=project.created_at,
                    files=files_list
                ))
            return ProjectsListResponse(projects=result)
            
        except Exception as e:
            print(f"Ошибка получения проектов: {e}")
            raise


    async def create_project(self, db, name: str, description: str = None, status: str = "active"):
        try:
            project_id = str(uuid.uuid4())
            new_project = ProjectDB(
                projectId=project_id, 
                name=name,
                description=description,
                status=status
                ) 
            
            db.add(new_project)
            db.commit()          
            db.refresh(new_project)
            
            
            return {
            "project": {
                "projectId": project_id, 
                "name": name,
                "description": description,
                "status": status,
                "created_at": new_project.created_at.isoformat() if new_project.created_at else None
                }
            }
        
        except Exception as e:
            db.rollback() 
            print(f"Error creating project: {e}") 
            raise e
    

    async def get_project_detail(self, db: Session, project_id: str):
    #Получение детальной информации о проекте
        try:
            project = db.query(ProjectDB).filter(ProjectDB.projectId == project_id).first()
            if not project:
                return None

            files_short = [FileShort(fileId=f.fileId, name=f.name) for f in project.files]
            
            return ProjectDetailResponse(
                projectId=project.projectId,
                name=project.name,
                description=project.description,
                status=project.status,
                created_at=project.created_at,
                updated_at=project.updated_at,
                files=files_short
            )
        except Exception as e:
            print(f"Error getting project detail: {e}")
            raise


    async def update_project(self, db: Session, project_id: str, name: Optional[str] = None, description: Optional[str] = None, status: Optional[str] = None):
        #Обновление информации о проекте
        try:
            project = db.query(ProjectDB).filter(ProjectDB.projectId == project_id).first()
            if not project:
                return None

            if name is not None:
                project.name = name
            if description is not None:
                project.description = description
            if status is not None:
                project.status = status

            project.updated_at = datetime.utcnow()
            db.commit()
            db.refresh(project)

            return ProjectShort(
                projectId=project.projectId,
                name=project.name,
                description=project.description,
                status=project.status,
                created_at=project.created_at
            )
        
        except Exception as e:
            db.rollback()
            print(f"Error updating project: {e}")
            raise


    async def delete_project(self, db, project_id: str):

        #Удаление проекта и всех его файлов
        try:
            project = db.query(ProjectDB).filter(ProjectDB.projectId == project_id).first()
            if not project:
                return False
            
            # Удаляем физические файлы проекта
            for file in project.files:
                file_path = os.path.join(settings.UPLOAD_DIR, f"{file.fileId}_{file.name}")
                if os.path.exists(file_path):
                    os.remove(file_path)
            
            # Удаляем проект (каскадные связи удалят связанные файлы)
            db.delete(project)
            db.commit()
            return True
            
        except Exception as e:
            db.rollback()
            print(f"Error deleting project: {e}")
            return False
        
      
    # Файлы
    async def upload_file(self, db, project_id: str, file_id: str, filename: str, download_link: str):
        # Проверяем существование проекта
        try:
            project = db.query(ProjectDB).filter(ProjectDB.projectId == project_id).first()
            if not project:
                return None

            #file_id = str(uuid.uuid4())
            new_file = FileDB(
                fileId=file_id,
                project_id=project_id,
                name=filename,
                downloadLink=download_link,
                uploadedAt=datetime.utcnow()
            )

            # Создаем пустой результат анализа
            analysis_result = AnalysisResultDB(
                file_id=file_id,
                status="empty",
                ageCategory=None,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            try:
                db.add(new_file)
                db.add(analysis_result)
                db.commit()

            except Exception as db_error:
                db.rollback()
                raise HTTPException(
                    status_code=500, 
                    detail=f"Ошибка базы данных при сохранении файла: {str(db_error)}"
                )
            
            # Проверяем, что файл действительно был сохранен
            saved_file = db.query(FileDB).filter(FileDB.fileId == file_id).first()
            if not saved_file:
                raise HTTPException(status_code=500, detail="Файл не был сохранен в базу данных")
            
            return FileUploadResponse(file={"fileId": file_id})
    
        except HTTPException:
            raise

        except ValueError as ve:
            raise HTTPException(status_code=400, detail=f"Ошибка валидации данных: {str(ve)}")
        
        except Exception as e:           
            raise HTTPException(
                status_code=500, 
                detail="Внутренняя ошибка сервера при обработке файла"
            )


    async def get_file_details(self, db, project_id: str, file_id: str):
        file = db.query(FileDB).filter(
            FileDB.fileId == file_id,
            FileDB.project_id == project_id
        ).first()
        
        if file:
             return {
                "fileId": file.fileId,
                "name": file.name,
                "downloadLink": file.downloadLink,
                "uploadedAt": file.uploadedAt.isoformat() if file.uploadedAt else None,
                "changes": []
            }
            # return {"fileId": file.fileId, "name": file.name, "status": "found"}
        else:
            return None
        
    # async def get_file_details(self, db, project_id: str, file_id: str):
    #     file = db.query(FileDB).filter(
    #         FileDB.fileId == file_id,
    #         FileDB.project_id == project_id
    #     ).first()
        
    #     try:
    #         if not file:
    #             return None

    #         changes_data = [
    #             {
    #                 "lineStartPosition": change.lineStartPosition,
    #                 "lineEndPosition": change.lineEndPosition,
    #                 "replacementLine": change.replacementLine
    #             }
    #             for change in file.changes
    #         ]

    #         file_detail = {
    #             "fileId": file.fileId,
    #             "name": file.name,
    #             "downloadLink": file.downloadLink,
    #             "uploadedAt": file.uploadedAt.isoformat(),
    #             "changes": changes_data
    #         }

    #         return FileDetailResponse(file=file_detail)
    #     except Exception as e:
           
    #         print(f"Ошибка при получении деталей файла: {str(e)}")
    #         return None


    async def delete_file(self, db, project_id: str, file_id: str):
        #Удаление файла и всех связанных данных
        try:
            file = db.query(FileDB).filter(
                FileDB.fileId == file_id,
                FileDB.project_id == project_id
            ).first()

            if not file:
                return False

            # Сохраняем информацию о файле перед удалением
            filename = file.name
            file_path = os.path.join(settings.UPLOAD_DIR, f"{file_id}_{filename}")

            # УДАЛЕНИЕ В ПРАВИЛЬНОМ ПОРЯДКЕ:
            
            #Удаляем findings (самые глубокие зависимости)
            if file.analysis_results:
                for category in file.analysis_results.categories:
                    # Удаляем все findings категории
                    db.query(AnalysisFindingDB).filter(
                        AnalysisFindingDB.category_id == category.id
                    ).delete()
                
                #Удаляем categories
                db.query(AnalysisCategoryDB).filter(
                    AnalysisCategoryDB.analysis_id == file.analysis_results.id
                ).delete()
                
                #Удаляем analysis_results
                db.query(AnalysisResultDB).filter(
                    AnalysisResultDB.file_id == file_id
                ).delete()

            #Удаляем changes
            db.query(FileChangeDB).filter(
                FileChangeDB.file_id == file_id
            ).delete()

            #Удаляем сам файл
            db.delete(file)
            db.commit()

            #Удаляем физический файл
            if os.path.exists(file_path):
                os.remove(file_path)
                print(f"Физический файл удален: {file_path}")

            return True
            
        except Exception as e:
            db.rollback()
            print(f"Error deleting file: {e}")
            return False


    # Анализ
    # async def start_analysis(self, db, project_id: str, file_id: str):
    #     file = db.query(FileDB).filter(
    #         FileDB.fileId == file_id,
    #         FileDB.project_id == project_id
    #     ).first()

    #     try:
    #         if not file:
    #             return None

    #         # Обновляем статус анализа
    #         analysis = db.query(AnalysisResultDB).filter(AnalysisResultDB.file_id == file_id).first()
    #         if analysis:
    #             analysis.status = "review"
    #             analysis.updated_at = datetime.utcnow()
    #             db.commit()

    #         return {"analysis_id": file_id, "status": "started"}
        
    #     except Exception as e:
           
    #         print(f"Ошибка анализа файла: {str(e)}")
    #         return None


    async def get_analysis_result(self, db, project_id: str, file_id: str):
        file = db.query(FileDB).filter(
            FileDB.fileId == file_id,
            FileDB.project_id == project_id
        ).first()

        try:
            if not file:
                return AnalysisResultResponse(status="empty")

            analysis = db.query(AnalysisResultDB).filter(AnalysisResultDB.file_id == file_id).first()

            if not analysis or analysis.status == "empty":
                return AnalysisResultResponse(status="empty")

            if analysis.status == "review":
                return AnalysisResultResponse(status="review")

            # Формируем полный результат для статуса "done"
            review_data = {
                "fileId": file_id,
                "ageCategory": analysis.ageCategory,
                "categories": []
            }

            for category in analysis.categories:
                category_data = {
                    "name": category.name,
                    "ageCategory": category.ageCategory,
                    "find": []
                }

                for finding in category.findings:
                    finding_data = {
                        "line": finding.line,
                        "lineStart": finding.lineStart,
                        "lineEnd": finding.lineEnd,
                        "recommendationPositive": finding.recommendationPositive,
                        "recommendationNegative": finding.recommendationNegative
                    }
                    category_data["find"].append(finding_data)

                review_data["categories"].append(category_data)

            return AnalysisResultResponse(status="done", review=review_data)

        except Exception as e:

            print(f"Ошибка анализа файла: {str(e)}")
            return None
        
    
    def save_analysis_findings(json_file_path: str, db_session: Session, category_id: int):
        """
        Сохраняет результаты анализа из JSON в базу данных
        """
        with open(json_file_path, 'r', encoding='utf-8') as f:
            findings_data = json.load(f)
        
        for finding_data in findings_data:
            finding = AnalysisFindingDB(
                category_id=category_id,
                line=finding_data.get('line', ''),
                lineStart=finding_data.get('lineStart', 0),
                lineEnd=finding_data.get('lineEnd', 0),
                recommendationPositive=finding_data.get('recommendationPositive', ''),
                recommendationNegative=finding_data.get('recommendationNegative', '')
            )
            db_session.add(finding)
        
        db_session.commit()


    # def save_analysis_result(self, db: Session, file_id: str, review_data: dict, review_status: str):
    #     try:
    #         import json
            
    #         # Удаляем старый анализ
    #         old_analysis = db.query(AnalysisResultDB).filter(AnalysisResultDB.file_id == file_id).first()
    #         if old_analysis:
    #             db.delete(old_analysis)

    #         # ✅ СОХРАНЯЕМ ВО ВСЕ ПОЛЯ МОДЕЛИ
    #         analysis = AnalysisResultDB(
    #             file_id=file_id,
    #             status=review_status,
    #             ageCategory=review_data.get("ageCategory", "") if review_data else "",
    #             # ✅ ЗАПОЛНЯЕМ JSON ПОЛЯ
    #             categories_json=json.dumps(review_data.get("categories", []), ensure_ascii=False) if review_data else "[]",
    #             analysis_data=json.dumps(review_data, ensure_ascii=False) if review_data else "{}",
    #             analysis_summary=json.dumps({
    #                 "age_category": review_data.get("ageCategory", "") if review_data else "",
    #                 "categories_count": len(review_data.get("categories", [])) if review_data else 0,
    #                 "status": review_status,
    #                 "timestamp": datetime.utcnow().isoformat()
    #             }, ensure_ascii=False) if review_data else "{}",
    #             created_at=datetime.utcnow(),
    #             updated_at=datetime.utcnow()
    #         )
    #         db.add(analysis)
    #         db.commit()
            
    #         print(f"💾 Сохранен анализ для {file_id}")
    #         print(f"📊 Возрастная категория: {review_data.get('ageCategory', 'N/A') if review_data else 'N/A'}")
    #         print(f"📋 Категории: {review_data.get('categories', []) if review_data else []}")
    #         return True

    #     except Exception as e:
    #         db.rollback()
    #         print(f"❌ Ошибка сохранения: {e}")
    #         import traceback
    #         traceback.print_exc()
    #         return False
    def save_analysis_result(self, db: Session, file_id: str, review_data: dict, review_status: str):
        try:
            import json
            
            print("🔍 [DEBUG] Начало сохранения анализа")
            print(f"🔍 [DEBUG] file_id: {file_id}")
            print(f"🔍 [DEBUG] review_status: {review_status}")
            print(f"🔍 [DEBUG] review_data тип: {type(review_data)}")
            print(f"🔍 [DEBUG] review_data содержимое: {review_data}")
            
            # ✅ ПРАВИЛЬНОЕ ИЗВЛЕЧЕНИЕ ageCategory ИЗ ВЛОЖЕННОЙ СТРУКТУРЫ
            age_category_value = ""
            if review_data and 'review' in review_data:
                age_category_value = review_data['review'].get('ageCategory', '')
                print(f"🔍 [DEBUG] Найден ageCategory в review: '{age_category_value}'")
            elif review_data:
                age_category_value = review_data.get('ageCategory', '')
                print(f"🔍 [DEBUG] Найден ageCategory напрямую: '{age_category_value}'")
            else:
                print("🔍 [DEBUG] review_data is None или пустой!")

            # Удаляем старый анализ
            old_analysis = db.query(AnalysisResultDB).filter(AnalysisResultDB.file_id == file_id).first()
            if old_analysis:
                print(f"🔍 [DEBUG] Удаляем старый анализ: {old_analysis.id}")
                db.delete(old_analysis)
                db.flush()

            # ✅ СОХРАНЯЕМ ПРАВИЛЬНЫЕ ДАННЫЕ
            analysis = AnalysisResultDB(
                file_id=file_id,
                status=review_status,
                ageCategory=age_category_value,  # ← ТЕПЕРЬ ЗДЕСЬ БУДЕТ '18+'
                categories_json=json.dumps(review_data.get('review', {}).get('categories', []), ensure_ascii=False) if review_data else "[]",
                analysis_data=json.dumps(review_data, ensure_ascii=False) if review_data else "{}",
                analysis_summary=json.dumps({
                    "age_category": age_category_value,
                    "categories_count": len(review_data.get('review', {}).get('categories', [])) if review_data else 0,
                    "status": review_status,
                    "timestamp": datetime.utcnow().isoformat()
                }, ensure_ascii=False) if review_data else "{}",
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            
            print(f"🔍 [DEBUG] Создан объект AnalysisResultDB:")
            print(f"🔍 [DEBUG] - ageCategory: '{analysis.ageCategory}'")
            print(f"🔍 [DEBUG] - status: '{analysis.status}'")
            
            db.add(analysis)
            db.commit()
            
            # ✅ ПРОВЕРЯЕМ СОХРАНЕННЫЕ ДАННЫЕ
            saved_record = db.query(AnalysisResultDB).filter(AnalysisResultDB.file_id == file_id).first()
            print(f"🔍 [DEBUG] Проверка сохраненной записи:")
            print(f"🔍 [DEBUG] - ID: {saved_record.id}")
            print(f"🔍 [DEBUG] - ageCategory в БД: '{saved_record.ageCategory}'")
            print(f"🔍 [DEBUG] - status в БД: '{saved_record.status}'")
            
            print(f"💾 Сохранен анализ для {file_id}")
            print(f"📊 Возрастная категория: {age_category_value}")
            print(f"📋 Категории: {review_data.get('review', {}).get('categories', []) if review_data else []}")
            return True

        except Exception as e:
            db.rollback()
            print(f"❌ Ошибка сохранения: {e}")
            import traceback
            traceback.print_exc()
            return False


# Инициализация базы данных
db_service = DatabaseService()