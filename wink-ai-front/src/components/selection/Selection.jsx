import cs from './Selection.module.css';

const Selection = ({options, onChange, value}) => {
    return (
        <select className={cs.select} onChange={onChange} value={value}>
            <option></option>
            { options ? options.map((item) => <option>{item}</option> ) : undefined }
        </select>
    );
};

export default Selection;