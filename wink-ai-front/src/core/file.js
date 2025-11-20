export class File {
    constructor (projectId, fileId, name, downloadLink, uploadedAt) {
        this.projectId = projectId;
        this.fileId = fileId;
        this.name = name;
        this.uploadedAt = uploadedAt;
    }

    getComposeFileId() {
        return this.getProjectId() + '-' + this.getFileId();
    }

    getProjectId () {
        return this.projectId;
    }

    getFileId() {
        return this.fileId;
    }

    getName() {
        return this.name;
    }

    getDownloadLink() {
        return `http://localhost:8000/api/v1/projects/${this.getProjectId()}/files/${this.getFileId()}/download`;
    }

    getUploadedAt() {
        return this.uploadedAt;
    }
}

export class FileReviewResult {
    constructor(fileReview, status) {
        this.fileReview = fileReview;
        this.status = status;
    }

    getFileReview() {
        return this.fileReview;
    }

    getStatus() {
        return this.status;
    }

    static fromJson(fileReviewResultJson) {
        const reviewStatus = fileReviewResultJson.status;
        const reviewJson = fileReviewResultJson.review;

        if (reviewJson && reviewStatus === "done") {
            const review = FileReview.fromJson(reviewJson);
            return new FileReviewResult(review, reviewStatus);
        }

        return new FileReviewResult(null, reviewStatus);
    }
}

export class FileReview {
    constructor(age, categories) {
        this.age = age;
        this.categories = categories;
    }

    getAge() {
        return this.age;
    }

    getCategories() {
        return this.categories;
    }

    static fromJson(fileReviewJson) {
        const age = fileReviewJson.ageCategory;
        const categories = fileReviewJson.categories.map(categoryJson => Category.fromJson(categoryJson));
        return new FileReview(age, categories);
    }
}

export class Category {
    constructor (name, age, categoryFinds) {
        this.name = name;
        this.age = age;
        this.categoryFinds = categoryFinds;
    }

    getName() {
        return this.name;
    }

    getAge() {
        return this.age;
    }

    getCategoryFinds() {
        return this.categoryFinds;
    }

    static fromJson(categoryJson) {
        const name = categoryJson.name;
        const age = categoryJson.ageCategory;
        const finds = categoryJson.find.map(findJson => CategoryFind.fromJson(findJson));
        return new Category(name, age, finds);
    }
}

export class CategoryFind {
    constructor (line, lineStartPosition, lineEndPosition, recommendationPositive, recommendationNegative) {
        this.line = line;
        this.lineStartPosition = lineStartPosition;
        this.lineEndPosition = lineEndPosition;
        this.recommendationPositive = recommendationPositive;
        this.recommendationNegative = recommendationNegative;
    }

    getLine() {
        return this.line;
    }

    getLineStartPosition() {
        return this.lineStartPosition;
    }

    getLineEndPosition() {
        return this.lineEndPosition;
    }

    getRecommendationPositive() {
        return this.recommendationPositive;
    }

    getRecommendationNegative() {
        return this.recommendationNegative;
    }

    static fromJson(categoryFindJson) {
        const line = categoryFindJson.line;
        const lineStartPosition = categoryFindJson.lineStart || categoryFindJson.lineStartPosition;
        const lineEndPosition = categoryFindJson.lineEnd || categoryFindJson.lineEndPosition;
        const recommendationPositive = categoryFindJson.recommendationPositive;
        const recommendationNegative = categoryFindJson.recommendationNegative;
        return new CategoryFind(line, lineStartPosition, lineEndPosition, recommendationPositive, recommendationNegative);
    }
}