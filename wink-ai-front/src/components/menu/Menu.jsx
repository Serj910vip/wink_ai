import cs from './Menu.module.css';
import iconProject from '../../assets/icons-projects-24.png';

const Menu = () => {
    return (
        <div className={cs.menu}>
            <div className={cs.title}>
                <span>СценаристAI</span>
            </div>
            <div className={cs.options}>
                <div className={cs.option}>
                    <img src={iconProject} />
                    <span>Все проекты</span>
                </div>
            </div>
        </div>
    );
};

export default Menu;