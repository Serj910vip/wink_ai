import cs from './PopupHandler.module.css';
import iconCrossMark from '../assets/icons-cross-mark-78.png';

const PopupHandler = ({element, onClose}) => {
    return (
        <div className={cs.popup}>
            {element}
            <div onClick={onClose} className={cs.crossMark}>
                <img src={iconCrossMark} />
            </div>
        </div>
    );
};

export default PopupHandler;