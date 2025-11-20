import cs from './ProjectCard.module.css';
import Button from '../button/Button';
import iconForward from '../../assets/icons-forward-24.png';
import iconModify from '../../assets/icons-modify-58.png';
import iconTrash from '../../assets/icons-trash-26.png';
import Status from '../status/Status';

const ProjectCard = ({project, onClickChange, onClickDelete, onClick}) => {

    const factoryStatusBy = (projectStatus) => {
        if (projectStatus === 'Active') {
            return {value: projectStatus, color: 'green'};
        }

        if (projectStatus === 'Inactive') {
            return {value: projectStatus, color: 'red'};
        }

        return {value: projectStatus, color: 'gray'};
    };

    return (
        <div className={cs.card}>
            <span className={cs.title}>{project.getName()}</span>
            <span className={cs.description}>{project.getDescription()}</span>
            <div className={cs.controller}>
                <Status status={factoryStatusBy(project.getStatus())} />
                <div className={cs.management}>
                    <img onClick={onClickChange}
                         className={cs.management_change}
                         src={iconModify}
                         alt="change" />
                    <img onClick={onClickDelete}
                         className={cs.management_delete}
                         src={iconTrash}
                         alt="delete" />
                </div>
            </div>
            <hr />
            <div className={cs.info}>
                <Button onClick={onClick}
                        image={iconForward}
                        text="Перейти к проекту" />
                <span>{project.getCreatedAt()}</span>
            </div>
        </div>
    );
};

export default ProjectCard;