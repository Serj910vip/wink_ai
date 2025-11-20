import cs from './StubNotFound.module.css';

const StubNotFound = ({hint}) => {
    return (
        <div className={cs.main}>
            <span className={cs.text1}>Ой, а тут же ничего нет :(</span>
            <span className={cs.text2}>хммммм, что это у нас тут... опять пытались что-то найти, но снова не смогли</span>
            <span className={cs.text3}>ну так попробуйте потыкать по кнопкам. может и получится что-то</span>
            <span className={cs.text3}>{hint}</span>
        </div>
    );
}

export default StubNotFound;