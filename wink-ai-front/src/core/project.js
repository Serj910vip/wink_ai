import {File} from './file';

export class Project {
    constructor(projectId, name, description, status, createdAt, files) {
        this.projectId = projectId;
        this.name = name;
        this.description = description;
        this.status = status;
        this.createdAt = createdAt;
        this.files = files;
    }

    getProjectId() {
        return this.projectId;
    }

    getName() {
        return this.name;
    }

    getDescription() {
        return this.description;
    }

    getStatus() {
        return this.status;
    }

    getCreatedAt() {
        return this.createdAt;
    }

    getFiles() {
        return this.files;
    }

    static fromJson(projectJson) {
        const files = projectJson.files
            .map(fileJson => new File(projectJson.projectId, fileJson.fileId, fileJson.name, fileJson.downloadLink, fileJson.uploadedAt));
        return new Project(projectJson.projectId, projectJson.name, projectJson.description, projectJson.status, projectJson.created_at, files);
    }
}