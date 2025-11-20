import cs from './App.module.css';
import { Routes, Route } from "react-router";
import { useState } from 'react';
import HomePage from './pages/home/HomePage';
import ProjectPage from './pages/project/ProjectPage';
import LoadingBar from './components/bar/LoadingBar';
import ReportFilePdfPage from './pages/report/ReportFilePdfPage';

const App = () => {

    const [isLoading, setLoading] = useState(false);

    return (
        <div className={cs.app}>
            { isLoading && <LoadingBar /> }
            <Routes>
                <Route index element={ <HomePage setLoading={setLoading} /> } />
                <Route path="project/:id" element={ <ProjectPage setLoading={setLoading} /> } />
                <Route path="report/project/:projectId/file/:fileId" element={ <ReportFilePdfPage /> } />
            </Routes>
        </div>
    );
}

export default App;
