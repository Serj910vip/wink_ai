import cs from './Input.module.css';

const Input = ({textarea, inputWidth, onChange, value}) => {
    const inputStyle = {
        '--input-width': inputWidth
    };

    return (
        <div>
            { textarea
                ? <textarea className={cs.input} style={inputStyle} onChange={onChange} value={value} />
                : <input className={cs.input} style={inputStyle} onChange={onChange} value={value} /> }
        </div>
    );
};

export default Input;