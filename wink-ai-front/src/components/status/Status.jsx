import cs from './Status.module.css';

const Status = ({ status, className }) => {
    const styles = {
        '--color': status.color
    };

    if (status.isLoading) {
        return (
            <div className={cs.status + ' ' + className} style={styles}>
                <span>{status.value}</span>
                <div className={cs.loaderContainer}>
                    <div className={cs.loader} />
                </div>
            </div>
        );
    }

    return (
        <div className={cs.status + ' ' + className} style={styles}>
            <span>{status.value}</span>
        </div>
    );
};

export default Status;