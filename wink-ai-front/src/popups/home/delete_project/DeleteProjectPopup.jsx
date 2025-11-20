import cs from './DeleteProjectPopup.module.css';
import Button from '../../../components/button/Button';

const DeleteProjectPopup = ({projectName, onCancelClick, onDeleteClick}) => {
    return (
        <div className={cs.popup}>
            <span className={cs.title}>Удаление проекта</span>
            <span className={cs.description}>Данную операцию нельзя будет обратить. Вы действительно уверены в своих действиях?</span>
            <span className={cs.confirm}>Проект "{projectName}" будет безвозратно удален.</span>
            <div className={cs.management}>
                <Button buttonColor="white"
                        buttonColorHover="gray"
                        buttonTextColor="black"
                        text="Отмена"
                        onClick={onCancelClick} />
                <Button buttonColor="red"
                        text="Удалить"
                        onClick={onDeleteClick} />
            </div>
        </div>
    );
};

export default DeleteProjectPopup;