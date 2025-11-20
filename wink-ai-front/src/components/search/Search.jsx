import cs from './Search.module.css';
import iconSearch from '../../assets/icons-search-30.png';

const Search = ({className}) => {
    return (
        <div className={cs.search + ' ' + className}>
            <img src={iconSearch} />
            <input placeholder="Ищите здесь сценарии..." />
        </div>
    );
};

export default Search;