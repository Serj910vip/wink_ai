import cs from './PdfViewer.module.css';
import { useState, useEffect } from 'react';
import {Document, Page, pdfjs} from 'react-pdf';
import 'react-pdf/dist/Page/AnnotationLayer.css';
import 'react-pdf/dist/Page/TextLayer.css';

pdfjs.GlobalWorkerOptions.workerSrc = `//cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js`;

const PdfViewer = ({file}) => {

    const [pdfFile, setPdfFile] = useState(file);
    const [pdfPageNumber, setPdfPageNumber] = useState(1);
    const [numPages, setNumPages] = useState(null);

    useEffect(
        () => {
            setPdfFile(file);
        },
        [file]
    );

    const onDocumentLoadSuccess = ({numPages}) => {
        setNumPages(numPages);
    };

    const goToPrevPage = () => {
        setPdfPageNumber(prev => Math.max(prev - 1, 1));
    };

    const goToNextPage = () => {
        setPdfPageNumber(prev => Math.min(prev + 1, numPages));
    };

    return (
        <div className={cs.viewer}>
            <div className="pdf-controls">
                {file && (
                    <div className="navigation-controls">
                        <button onClick={goToPrevPage} disabled={pdfPageNumber <= 1}>
                            ◀ Назад
                        </button>

                        <span className="page-info">
              Страница {pdfPageNumber} из {numPages || '--'}
            </span>

                        <button onClick={goToNextPage} disabled={pdfPageNumber >= numPages}>
                            Вперед ▶
                        </button>
                    </div>
                )}
            </div>

            <div className="pdf-container">
                {file ? (
                    <Document
                        file={pdfFile}
                        onLoadSuccess={onDocumentLoadSuccess}
                        loading={<div>Загрузка PDF...</div>}
                        error={<div>Ошибка загрузки PDF</div>}>
                        <Page pageNumber={pdfPageNumber}
                              scale="1.1"
                              loading={<div>Загрузка страницы...</div>} />
                    </Document>
                ) : (
                    <div className="placeholder">
                        📄 Загрузите PDF файл для просмотра
                    </div>
                )}
            </div>
        </div>
    );
}

export default PdfViewer;