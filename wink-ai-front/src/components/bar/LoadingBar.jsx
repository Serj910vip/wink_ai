import cs from './LoadingBar.module.css';

const LoadingBar = () => {
    return (
        <div className={cs.main}>
            <div className={cs.thumb} />
        </div>
    );
};

export default LoadingBar;