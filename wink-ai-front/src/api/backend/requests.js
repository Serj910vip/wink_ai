import {createProject, deleteProject, downloadFile, projects, projectDetails, projectUpdate, reviewFile, reviewFileResult, uploadFile} from './api';

export async function requestProjects() {
    const info = projects();

    try {
        console.log(`request to ${JSON.stringify(info)}`);
        const response = await fetch(info.path, {
            method: info.method
        });

        const json = await response.json();
        console.log(json);
        return json;
    } catch (error) {
        console.error('Ошибка отправки:', error);
    }
}

export async function requestProjectDetails(projectId) {
    const info = projectDetails(projectId);

    try {
        console.log(`request to ${JSON.stringify(info)} by ${projectId}`);
        const response = await fetch(info.path, {
            method: info.method
        });

        const json = await response.json();
        console.log(json);
        return json;
    } catch (error) {
        console.error('Ошибка отправки:', error);
    }
}

export async function requestProjectUpdate(project) {
    const info = projectUpdate(project.getProjectId());

    const body = {
        name: project.getName(),
        description: project.getDescription(),
        status: project.getStatus()
    };

    try {
        console.log(`request to ${JSON.stringify(info)} with ${JSON.stringify(project)}`);

        const response = await fetch(info.path, {
            method: info.method,
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(body)
        });

        const json = await response.json();
        console.log(json);
        return json;
    } catch (error) {
        console.error('Ошибка отправки:', error);
    }
}

export async function requestCreateProject(project) {
    const info = createProject(project.getName());

    const params = new URLSearchParams({
        description: project.getDescription(),
        status: project.getStatus()
    });

    try {
        console.log(`request to ${JSON.stringify(info)} with ${JSON.stringify(project)}`);
        const url = `${info.path}?${params.toString()}`;

        const response = await fetch(url, {
            method: info.method
        });

        const json = await response.json();
        console.log(json);
        return json;
    } catch (error) {
        console.error('Ошибка отправки:', error);
    }
}

export async function requestDeleteProject(projectId) {
    const info = deleteProject(projectId);

    try {
        console.log(`request to ${JSON.stringify(info)} by ${projectId}`);
        const response = await fetch(info.path, {
            method: info.method
        });

        const json = await response.json();
        console.log(json);
        return json;
    } catch (error) {
        console.error('Ошибка отправки:', error);
    }
}

export async function requestUploadFile(projectId, blob, fileName) {
    const info = uploadFile(projectId);

    const formData = new FormData();
    formData.append('file', blob, fileName);
    formData.append('fileName', fileName);

    try {
        console.log(`request to ${JSON.stringify(info)} by ${fileName} in ${projectId}`);
        console.log(blob);
        const response = await fetch(info.path, {
            method: info.method,
            body: formData
        });

        const json = await response.json();
        console.log(json);
        return json;
    } catch (error) {
        console.error('Ошибка отправки:', error);
    }
}

export async function requestDownloadFile(downloadLink) {
    try {
        console.log(`request to ${downloadLink}`);
        const response = await fetch(downloadLink);

        if (!response.ok) {
            throw new Error();
        }

        const blob = await response.blob();
        console.log(blob);
        return blob;
    } catch (error) {
        console.error('File download error:', error);
    }
}

export async function requestReviewFile(projectId, fileId) {
    const info = reviewFile(projectId, fileId);

    try {
        console.log(`request to ${JSON.stringify(info)} by ${fileId} in ${projectId}`);
        const response = await fetch(info.path, {
            method: info.method
        });

        const json = await response.json();
        console.log(json);
        return json;
    } catch (error) {
        console.error('Ошибка отправки:', error);
    }
}

export async function requestReviewFileResult(projectId, fileId, isRequiredReview) {
    const info = reviewFileResult(projectId, fileId, isRequiredReview);

    try {
        console.log(`request to ${JSON.stringify(info)} by ${fileId} in ${projectId}, review: ${isRequiredReview}`);
        const response = await fetch(info.path, {
            method: info.method
        });

        const json = await response.json();
        console.log(json);
        return json;
    } catch (error) {
        console.error('Ошибка отправки:', error);
    }
}