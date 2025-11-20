import { useRef } from "react";

import cs from './FileUploader.module.css';
import iconUploadDocument from '../../../assets/icons-upload-document-96.png';
import Button from '../../../components/button/Button';

const FileUploader = ({onSelected, type}) => {

    const inputRef = useRef(null);

    function selectFile() {
        inputRef.current.click();
    }

    return (
        <div onClick={selectFile} className={cs.uploader}>
            <img className={cs.icon} src={iconUploadDocument} />
            <span className={cs.title}>Загрузить файл</span>
            <span className={cs.desc}>Перетащите сюда или нажмите</span>
            <Button text="Выбрать файл"
                    buttonColor="white"
                    buttonColorHover="lightgray"
                    buttonTextColor="black" />
            <input
                type="file"
                accept={type}
                onChange={onSelected}
                className="file-input"
                ref={inputRef}
                style={{ display: 'none' }} />
        </div>
    );
};

export default FileUploader;