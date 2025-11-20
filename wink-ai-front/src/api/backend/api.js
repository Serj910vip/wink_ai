const origin = () => "http://localhost:8000";
const api = () => "/api/v1";
const base = () => origin() + api();

export const projects = () => {return {path: base() + `/projects`, method: "GET"};};

export const projectDetails = (projectId) => {return {path: base() + `/projects/${projectId}`, method: "GET"};};

export const projectUpdate = (projectId) => {return {path: base() + `/projects/${projectId}`, method: "PUT"};};

export const createProject = (projectName) => {return {path: base() + `/projects/${projectName}`, method: "POST"};};

export const deleteProject = (projectId) => {return {path: base() + `/projects/${projectId}`, method: "DELETE"};};

export const uploadFile = (projectId) => {return {path: base() + `/projects/${projectId}/files/upload`, method: "POST"};};

export const requestFile = (projectId, fileId) => {return {path: base() + `/projects/${projectId}/files/${fileId}`, method: "GET"};};

export const projectFile = (projectId, fileId) => {return {path: base() + `/projects/${projectId}/files/${fileId}`, method: "GET"};};

export const reviewFile = (projectId, fileId) => {return {path: base() + `/projects/${projectId}/files/${fileId}/review`, method: "POST"};};

export const reviewFileResult = (projectId, fileId, isRequiredReview) => {return {path: base() + `/projects/${projectId}/files/${fileId}/review/result?${isRequiredReview ? "review" : ""}`, method: "GET"};};