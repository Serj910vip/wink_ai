import cs from './Category.module.css';
import CategoryItem from './item/CategoryItem';
import Status from '../status/Status';

const Category = ({name, age, className, categoryFinds, isShowHintForever = false}) => {
    return (
        <div className={cs.category + ' ' + className}>
            <div className={cs.header}>
                <span className={cs.headerName}>{name}</span>
                <Status status={age} />
            </div>
            {categoryFinds.map((find, index) => (
                <>
                    {index > 0 && <hr />}
                    <CategoryItem find={find} isShowHintForever={isShowHintForever} />
                </>
            ))}
        </div>
    );
};

export default Category;