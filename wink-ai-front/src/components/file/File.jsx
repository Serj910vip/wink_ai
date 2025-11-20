import cs from './File.module.css';
import Status from '../../components/status/Status';
import Button from '../../components/button/Button';

const File = ({icon, ageCategory, status, onClick, file, onSendToReview}) => {
    return (
        <div className={cs.file} onClick={() => onClick(file)}>
            <img className={cs.icon} src={icon} />
            <span className={cs.name}>{file.getName()}</span>
            <Status className={cs.age} status={ageCategory} />
            <Status className={cs.status} status={status} />
            <Button text="Отправить на анализ"
                    onClick={() => onSendToReview(file)} />
        </div>
    );
};

export default File;