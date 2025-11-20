import cs from './Button.module.css';

const Button = ({text, image, onClick, buttonColor, buttonTextColor, buttonColorHover, imageSize}) => {
    const buttonStyle = {
        '--button-color': buttonColor,
        '--button-text-color': buttonTextColor,
        '--button-color-hover': buttonColorHover,
        '--image-size': imageSize
    };

    return (
        <div onClick={onClick} className={cs.button} style={buttonStyle}>
            { image ? <img src={image} /> : undefined }
            <span>{text}</span>
        </div>
    );
}

export default Button;