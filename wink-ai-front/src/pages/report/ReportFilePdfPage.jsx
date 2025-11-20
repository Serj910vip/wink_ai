import { useState, useEffect } from 'react';
import { useParams, useNavigate } from "react-router";
import { requestReviewFileResult } from '../../api/backend/requests';
import { FileReviewResult } from '../../core/file';
import Category from '../../components/category/Category';
import cs from './ReportFilePdfPage.module.css';

const ReportFilePdfPage = () => {

    const nav = useNavigate();
    let { projectId, fileId } = useParams();
    const [fileReviewResult, setFileReviewResult] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        requestReviewFileResult(projectId, fileId, true)
            .then(json => {
                if (document.title === `${fileId}.pdf`) return;
                const result = FileReviewResult.fromJson(json);
                setFileReviewResult(result);
                setLoading(false);
                document.title = `${fileId}.pdf`;
                setTimeout(
                    () => {
                        window.print();
                        nav(-1);
                    },
                    1000
                );
            })
            .catch(err => {
                console.error("Ошибка загрузки отчёта:", err);
                setLoading(false);
            });
    }, [projectId, fileId]);

    const factoryStatus = (reviewAge) => {
        if (reviewAge === "18+") {
            return {value: reviewAge, color: "red"};
        }
        if (reviewAge === "16+") {
            return {value: reviewAge, color: "crimson"};
        }
        if (reviewAge === "12+") {
            return {value: reviewAge, color: "yellow"};
        }
        if (reviewAge === "6+") {
            return {value: reviewAge, color: "yellowgreen"};
        }
        if (reviewAge === "0+") {
            return {value: reviewAge, color: "green"};
        }
        return {value: "Неопределено", color: "gray"};
    };

    if (loading) {
        return <div className={cs.loading}>Загрузка отчёта...</div>;
    }

    if (!fileReviewResult || fileReviewResult.getStatus() !== "done") {
        return <div className={cs.error}>Отчёт недоступен. Файл ещё не проанализирован.</div>;
    }

    const review = fileReviewResult.getFileReview();
    const ageCategory = review.getAge();
    const categories = review.getCategories();

    return (
        <div className={cs.reportPage}>
            <div className={cs.header}>
                <h1>Отчёт об анализе возрастного рейтинга</h1>
                <div className={cs.ageRating}>
                    <span className={cs.label}>Итоговый рейтинг:</span>
                    <span className={cs.rating} style={{backgroundColor: factoryStatus(ageCategory).color}}>
                        {ageCategory || "Не определено"}
                    </span>
                </div>
            </div>

            <div className={cs.categories}>
                <h2>Категории нарушений</h2>
                {categories && categories.length > 0 ? (
                    categories.map((category, index) => (
                        <Category
                            key={index}
                            className={cs.category}
                            name={category.getName()}
                            age={factoryStatus(category.getAge())}
                            categoryFinds={category.getCategoryFinds()}
                            isShowHintForever={true} />
                    ))
                ) : (
                    <p>Нарушений не обнаружено</p>
                )}
            </div>
        </div>
    );
}

export default ReportFilePdfPage;