import { useState, useEffect } from 'react';
import { useParams, useNavigate } from "react-router";

import cs from './ProjectPage.module.css';
import FileViewer from './file/FileViewer';
import FileUploader from './file/FileUploader';
import File from '../../components/file/File';
import iconPdf from '../../assets/icons-pdf-50.png';
import iconDocx from '../../assets/icons-docx-80.png';
import Button from '../../components/button/Button';
import Category from '../../components/category/Category';
import {FileReviewResult} from '../../core/file';
import {Project} from '../../core/project';
import {
    requestProjectDetails,
    requestReviewFile,
    requestReviewFileResult,
    requestUploadFile,
    requestDownloadFile
} from '../../api/backend/requests';
import StubNotFound from '../../components/stub/StubNotFound';

const ProjectPage = ({setLoading}) => {

    const nav = useNavigate();
    let { id } = useParams();

    const [isOpenFile, setOpenFile] = useState(false);
    const [openFileId, setOpenFileId] = useState(null);
    const [fileViewer, setFileViewer] = useState(null);
    const [fileReviewResult, setFileReviewResult] = useState(null);
    const [projectFiles, setProjectFiles] = useState(null);
    const [projectFilesStatuses, setProjectFilesStatuses] = useState({});

    useEffect(
        () => {
            const run = () => {
                setLoading(true);
                requestProjectDetails(id)
                    .then(async json => {
                        if (!json) {
                            console.error('Проект не найден');
                            setLoading(false);
                            return;
                        }
                        const project = Project.fromJson(json);
                        const files = project.getFiles();
                        let filesStatuses = {};
                        for (const file of files) {
                            await requestReviewFileResult(file.getProjectId(), file.getFileId(), false)
                                .then(json => {
                                    if (json) {
                                        const fileReviewResult = FileReviewResult.fromJson(json);
                                        const fileReview = fileReviewResult.getFileReview();
                                        filesStatuses = {
                                            ...filesStatuses,
                                            [file.getComposeFileId()]: {
                                                status: fileReviewResult.getStatus(),
                                                age: fileReview && fileReview.getAge(),
                                                isLoading: fileReviewResult.getStatus() === "review",
                                            }
                                        }
                                    }
                                })
                                .catch(err => {
                                    console.error('Ошибка загрузки статуса файла:', err);
                                });
                        }
                        setProjectFilesStatuses(filesStatuses);
                        setProjectFiles(files);
                        setLoading(false);
                    })
                    .catch(error => {
                        console.error('Ошибка загрузки проекта:', error);
                        setLoading(false);
                    });
            };

            run();

            const interval = setInterval(run, 1000);

            return () => clearInterval(interval);
        },
        [id]
    );

    const onFileChange = (event) => {
        setLoading(true);
        const selectedFile = event.target.files[0];
        const fileViewer = fileViewerFactory(selectedFile);
        if (fileViewer) {
            requestUploadFile(id, selectedFile, selectedFile.name)
                .then(() => setLoading(false));
            setFileViewer(fileViewerFactory(selectedFile));
            setOpenFile(true);
        }
    };

    const fileViewerFactory = (file) => {
        const type = file.type;
        if (type === 'application/vnd.openxmlformats-officedocument.wordprocessingml.document') {
            return (<FileViewer file={file} docxViewer projectId={id} />);
        } else if (type === 'application/pdf') {
            return (<FileViewer file={file} pdfViewer projectId={id} />);
        }
    };

    const uploadNewFile = () => {
        setFileViewer(null);
        setOpenFile(false);
    };

    const onClickFile = (file) => {
        setLoading(true);
        requestReviewFileResult(file.getProjectId(), file.getFileId(), true)
            .then(json => {
                requestDownloadFile(file.getDownloadLink())
                    .then(
                        blob => {
                            blob.name = file.getName();
                            setFileViewer(fileViewerFactory(blob));
                            const fileReviewResult = FileReviewResult.fromJson(json);
                            setOpenFile(true);
                            setOpenFileId(file.getFileId());
                            setFileReviewResult(fileReviewResult);
                            setLoading(false);
                        }
                    )
                    .catch(() => alert("Не удалось скачать файл"));
            });
    };

    const iconFactoryByFilename = (filename) => {
        const type = filename.split(".")[1];
        if (type === "pdf") {
            return iconPdf;
        } else {
            return iconDocx;
        }
    };

    const sendFileToReview = (file) => {
        setLoading(true);
        requestReviewFile(file.getProjectId(), file.getFileId())
            .then(() => setLoading(false));
    };

    const factoryFileReviewStatus = (file, reviewStatuses) => {
        const reviewStatus = reviewStatuses && reviewStatuses[file.getComposeFileId()].status;
        if (reviewStatus === "empty") {
            return {value: "Не обрабатывается", color: "gray"};
        }
        if (reviewStatus === "review") {
            return {value: "Обрабатывается", color: "#a6d13c", isLoading: true};
        }
        if (reviewStatus === "done") {
            return {value: "Завершено", color: "green"};
        }
        return {value: "Неизвестно", color: "red"};
    };

    const factoryFileReviewAgeCategory = (file, reviewStatuses) => {
        const review = reviewStatuses && reviewStatuses[file.getComposeFileId()];
        const reviewAge = review.age;
        const isLoading = review.isLoading;
        return factoryStatus(reviewAge, isLoading);
    };

    const factoryStatus = (reviewAge, isLoading) => {
        if (reviewAge === "18+") {
            return {value: reviewAge, color: "red", isLoading: isLoading};
        }
        if (reviewAge === "16+") {
            return {value: reviewAge, color: "crimson", isLoading: isLoading};
        }
        if (reviewAge === "12+") {
            return {value: reviewAge, color: "yellow", isLoading: isLoading};
        }
        if (reviewAge === "6+") {
            return {value: reviewAge, color: "yellowgreen", isLoading: isLoading};
        }
        if (reviewAge === "0+") {
            return {value: reviewAge, color: "green", isLoading: isLoading};
        }
        return {value: "💔", color: "gray", isLoading: isLoading};
    }

    return (
        <div className={cs.page}>
            <div className={cs.fileContainer}>
                <div className={cs.file}>
                    { isOpenFile
                        ? fileViewer
                        : <FileUploader onSelected={onFileChange}
                                        onClick={() => setOpenFile(true)}
                                        type=".pdf, .docx, .doc" /> }
                </div>
                <div className={cs.files}>
                    { projectFiles && projectFiles.map(file => <File file={file}
                                                                     status={factoryFileReviewStatus(file, projectFilesStatuses)}
                                                                     ageCategory={factoryFileReviewAgeCategory(file, projectFilesStatuses)}
                                                                     icon={iconFactoryByFilename(file.getName())}
                                                                     onClick={onClickFile}
                                                                     onSendToReview={sendFileToReview} />
                    ) }
                    <Button text="Загрузить новый файл"
                            onClick={uploadNewFile} />
                </div>
            </div>
            <div className={cs.report}>
                <div className={cs.analysis}>
                    {fileReviewResult && fileReviewResult.getStatus() === "done" && fileReviewResult.getFileReview().getCategories()
                        && fileReviewResult.getFileReview().getCategories().map(category => {
                            return <Category className={cs.category}
                                             name={category.getName()}
                                             age={factoryStatus(category.getAge(), false)}
                                             categoryFinds={category.getCategoryFinds()} />
                        })}
                    { (!fileReviewResult || fileReviewResult.getStatus() !== "done" || !fileReviewResult.getFileReview().getCategories())
                        && <StubNotFound hint="Попробуйте загрузить файл, выбрать его или отправить на ревью могущественной нейросети" /> }
                </div>
                { fileReviewResult && fileReviewResult.getStatus() === "done" && fileReviewResult.getFileReview().getCategories()
                    && <Button text="Получить PDF отчет" 
                               onClick={() => nav(`/report/project/${id}/file/${openFileId}`)} /> }
            </div>
        </div>
    );
}

export default ProjectPage;