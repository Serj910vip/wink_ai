import {useState} from 'react';
import cs from './CategoryItem.module.css';
import Button from '../../button/Button';
import iconThumbsUp from '../../../assets/icons-thumbs-up-24.png';
import iconThumbsDown from '../../../assets/icons-thumbs-down-24.png';
import iconEye from '../../../assets/icons-eye-24.png';

const CategoryItem = ({find, onClick, isShowHintForever}) => {

    const [hint, setHint] = useState(null);

    const showPositive = () => {
        setHint(find.getRecommendationPositive());
    };

    const showNegative = () => {
        setHint(find.getRecommendationNegative());
    };

    return (
        <div className={cs.item} onClick={onClick}>
            <div className={cs.main}>
                <span className={cs.text}>{find.getLine()}</span>
                { !isShowHintForever &&
                    <div className={cs.buttons}>
                        <Button text="Положительный"
                                image={iconThumbsUp}
                                buttonColor="rgba(0, 0, 0, 0.1)"
                                buttonColorHover="greenyellow"
                                imageSize="18px"
                                onClick={showPositive} />
                        <Button text="Отрицательный"
                                image={iconThumbsDown}
                                buttonColor="rgba(0, 0, 0, 0.1)"
                                buttonColorHover="red"
                                imageSize="18px"
                                onClick={showNegative} />
                    </div>
                }
                <img className={cs.eye} src={iconEye}/>
            </div>
            { hint && !isShowHintForever &&
                <div className={cs.hint}>
                    <span style={{fontWeight: "bold"}}>Подсказка:</span>
                    <span>{hint}</span>
                </div>
            }
            { isShowHintForever &&
                <>
                    <div className={cs.hint}>
                        <span style={{fontWeight: "bold"}}>Подсказка:</span>
                        <span>{find.getRecommendationPositive()}</span>
                    </div>
                    <div className={cs.hint}>
                        <span style={{fontWeight: "bold"}}>Или</span>
                        <span>{find.getRecommendationNegative()}</span>
                    </div>
                </>
            }
        </div>
    );
};

export default CategoryItem;