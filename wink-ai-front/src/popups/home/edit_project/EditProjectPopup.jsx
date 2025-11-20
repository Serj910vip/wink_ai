import { useState, useEffect } from 'react';

import cs from './EditProjectPopup.module.css';
import Input from '../../../components/input/Input';
import Selection from '../../../components/selection/Selection';
import Button from '../../../components/button/Button';
import {Project} from '../../../core/project';

const EditProjectPopup = ({onConfirmEdit, trackedProject}) => {

    const [projectName, setProjectName] = useState(trackedProject && trackedProject.getName() || "");
    const [projectDescription, setProjectDescription] = useState(trackedProject && trackedProject.getDescription() || "");
    const [projectStatus, setProjectStatus] = useState(trackedProject && trackedProject.getStatus());

    useEffect(() => {console.log(trackedProject)}, [trackedProject]);

    return (
        <div className={cs.popup}>
            <span className={cs.title}>Редактирование проекта</span>
            <span className={cs.description}>Обновление деталей о проекте</span>
            <div className={cs.projectName}>
                <span>Project Name</span>
                <Input onChange={event => setProjectName(event.target.value)}
                       value={projectName}
                       inputWidth="95%" />
            </div>
            <div className={cs.projectDescription}>
                <span>Project Description</span>
                <Input onChange={event => setProjectDescription(event.target.value)}
                       value={projectDescription}
                       inputWidth="95%"
                       textarea />
            </div>
            <div className={cs.projectStatus}>
                <span>Project Status</span>
                <Selection onChange={event => setProjectStatus(event.target.value)}
                           value={projectStatus}
                           options={['Active', 'Inactive']} />
            </div>
            <Button onClick={() => onConfirmEdit(new Project(
                trackedProject && trackedProject.getProjectId(),
                         projectName,
                         projectDescription,
                         projectStatus,
                         trackedProject && trackedProject.getFiles()
                    ))}
                    text="Сохранить изменения" />
        </div>
    );
};

export default EditProjectPopup;