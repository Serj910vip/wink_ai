import { useState, useEffect } from 'react';
import { useNavigate } from "react-router";

import cs from './HomePage.module.css';
import Menu from '../../components/menu/Menu';
import Search from '../../components/search/Search';
import Button from '../../components/button/Button';
import iconPlus from '../../assets/icons-plus-48.png';
import ProjectCard from '../../components/project_card/ProjectCard';
import PopupHandler from '../../popups/PopupHandler';
import EditProjectPopup from '../../popups/home/edit_project/EditProjectPopup';
import DeleteProjectPopup from '../../popups/home/delete_project/DeleteProjectPopup';
import {requestProjects, requestDeleteProject, requestCreateProject, requestProjectUpdate} from '../../api/backend/requests';
import {Project} from '../../core/project';
import StubNotFound from '../../components/stub/StubNotFound';

const HomePage = ({setLoading}) => {

    const nav = useNavigate();

    const [projects, setProjects] = useState(null);
    const [trackedProject, setTrackedProject] = useState(null);

    const [isShowEditProjectPopup, setShowEditProjectPopup] = useState(false);
    const [isShowDeleteProjectPopup, setShowDeleteProjectPopup] = useState(false);

    useEffect(
        () => {
            const run = () => {
                setLoading(true);
                requestProjects()
                    .then(json => {
                        if (json && json.projects) {
                            const projects = json.projects.map(projectJson => Project.fromJson(projectJson));
                            if (projects.length > 0) {
                                setProjects(projects);
                            } else {
                                setProjects([]);
                            }
                        } else {
                            setProjects([]);
                        }
                        setLoading(false);
                    })
                    .catch(error => {
                        console.error('Ошибка загрузки проектов:', error);
                        setProjects([]);
                        setLoading(false);
                    });
            };

            run();

            const interval = setInterval(run, 1000);

            return () => clearInterval(interval);
        },
        []
    );

    const clickCreateProject = () => {
        setTrackedProject(null);
        setShowEditProjectPopup(true);
    }

    const clickChangeProject = (project) => {
        setTrackedProject(project);
        setShowEditProjectPopup(true);
    }

    const confirmEditProject = (project) => {
        if (!project.getProjectId()) {
            setLoading(true);
            requestCreateProject(project)
                .then(() => setLoading(false));
        } else {
            setLoading(true);
            requestProjectUpdate(project)
                .then(() => setLoading(false));
        }

        setShowEditProjectPopup(false);
    }

    const clickDeleteProject = (project) => {
        setTrackedProject(project);
        setShowDeleteProjectPopup(true);
    }

    const confirmDeleteProject = () => {
        setLoading(true);
        requestDeleteProject(trackedProject.getProjectId())
            .then(() => setLoading(false));
        setShowDeleteProjectPopup(false);
    }

    return (
        <div className={cs.home}>
            { isShowEditProjectPopup
                ? <PopupHandler
                    element={ <EditProjectPopup onConfirmEdit={confirmEditProject}
                                                trackedProject={trackedProject} /> }
                    onClose={() => setShowEditProjectPopup(false)} />
                : undefined }
            { isShowDeleteProjectPopup
                ? <PopupHandler
                    element={ <DeleteProjectPopup onDeleteClick={confirmDeleteProject}
                                                  projectName={trackedProject.getName()}
                                                  onCancelClick={() => setShowDeleteProjectPopup(false)} /> }
                    onClose={() => setShowDeleteProjectPopup(false)} />
                : undefined }
            <div className={cs.leftBarMenu}>
                <Menu />
            </div>
            <div className={cs.mainBar}>
                <div className={cs.mainBar_management}>
                    <Search className={cs.search} />
                    <Button onClick={clickCreateProject}
                            image={iconPlus}
                            text="Создать проект" />
                </div>
                <div className={cs.mainBar_cardContent}>
                    { projects && projects.map(project => <ProjectCard project={project}
                                                                       onClick={() => nav(`/project/${project.getProjectId()}`)}
                                                                       onClickChange={() => clickChangeProject(project)}
                                                                       onClickDelete={() => clickDeleteProject(project)}
                                                                       key={project.getProjectId()} />
                    ) }
                    { !projects && <StubNotFound hint="Попробуйте создать проект" /> }
                </div>
            </div>
        </div>
    );
};

export default HomePage;