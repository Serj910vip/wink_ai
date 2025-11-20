import cs from './FileViewer.module.css';
import PdfViewer from './pdf/PdfViewer';
import DocxViewer from './docx/DocxViewer';
import Button from '../../../components/button/Button';
import { useState } from 'react';
import {requestUploadFile} from '../../../api/backend/requests';

const FileViewer = ({pdfViewer, docxViewer, file, projectId}) => {

    const [update, setUpdate] = useState(0);

    const clickUpload = () => {
        setUpdate(prev => prev + 1);
    };

    const uploadFile = (fileName, blob) => {
        requestUploadFile(projectId, blob, fileName);
    };

    return (
        <div>
            { pdfViewer
                ? <PdfViewer file={file} />
                : undefined }
            { docxViewer
                ? <DocxViewer file={file}
                              updateState={update}
                              onUpload={uploadFile} />
                : undefined }
            { docxViewer &&
                <Button text="Загрузить изменения в файле на сервер"
                        onClick={clickUpload} />
            }
        </div>
    );
};

export default FileViewer;