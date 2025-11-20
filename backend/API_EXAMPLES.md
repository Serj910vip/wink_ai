# API Response Examples

Примеры ответов API для интеграции frontend.

## 1. POST /api/v1/analyze

**Request:**
```bash
curl -X POST "http://localhost:8000/api/v1/analyze" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@screenplay.pdf"
```

**Response (200 OK):**
```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "processing",
  "message": "Analysis started. Use /status/{task_id} to check progress."
}
```

## 2. GET /api/v1/status/{task_id}

**Request:**
```bash
curl -X GET "http://localhost:8000/api/v1/status/550e8400-e29b-41d4-a716-446655440000"
```

**Response - Processing (200 OK):**
```json
{
  "status": "processing",
  "progress": 50,
  "message": "Analyzing 15 scenes..."
}
```

**Response - Completed (200 OK):**
```json
{
  "status": "completed",
  "progress": 100,
  "message": "Analysis complete",
  "report_id": "650e8400-e29b-41d4-a716-446655440000"
}
```

**Response - Error:**
```json
{
  "status": "error",
  "progress": 0,
  "message": "Error: Unsupported file format"
}
```

## 3. GET /api/v1/report/{task_id}

**Request:**
```bash
curl -X GET "http://localhost:8000/api/v1/report/550e8400-e29b-41d4-a716-446655440000"
```

**Response (200 OK):**
```json
{
  "screenplay_id": "650e8400-e29b-41d4-a716-446655440000",
  "title": "ТЕСТОВЫЙ СЦЕНАРИЙ",
  "total_scenes": 15,
  "total_pages": 45,
  "final_rating": "16+",
  "confidence": 0.85,
  "categories": {
    "violence": {
      "category": "violence",
      "overall_severity": "Moderate",
      "episode_count": 3,
      "affected_scenes_count": 2,
      "percentage_of_scenes": 13.33,
      "instances": [
        {
          "violation_type": "violence",
          "severity": "Moderate",
          "text": "драка",
          "context": "...начинается жестокая драка между персонажами...",
          "scene_number": 5,
          "line_number": 45,
          "page_number": 15,
          "keywords_found": ["драка"],
          "confidence": 0.8,
          "recommendation": "Можно смягчить описание действий или последствий для снижения рейтинга.",
          "is_false_positive": false
        }
      ]
    },
    "profanity": {
      "category": "profanity",
      "overall_severity": "Severe",
      "episode_count": 5,
      "affected_scenes_count": 4,
      "percentage_of_scenes": 26.67,
      "instances": [...]
    },
    "erotic": {
      "category": "erotic",
      "overall_severity": "None",
      "episode_count": 0,
      "affected_scenes_count": 0,
      "percentage_of_scenes": 0,
      "instances": []
    },
    "alcohol_drugs": {
      "category": "alcohol_drugs",
      "overall_severity": "Mild",
      "episode_count": 2,
      "affected_scenes_count": 2,
      "percentage_of_scenes": 13.33,
      "instances": [...]
    },
    "scary": {
      "category": "scary",
      "overall_severity": "None",
      "episode_count": 0,
      "affected_scenes_count": 0,
      "percentage_of_scenes": 0,
      "instances": []
    }
  },
  "scenes": [
    {
      "scene_number": 1,
      "violations": [],
      "suggested_rating": "0+",
      "is_problematic": false
    },
    {
      "scene_number": 5,
      "violations": [
        {
          "violation_type": "violence",
          "severity": "Moderate",
          "text": "драка",
          "context": "...начинается жестокая драка...",
          "scene_number": 5,
          "line_number": 45,
          "page_number": 15,
          "keywords_found": ["драка"],
          "confidence": 0.8,
          "recommendation": "Можно смягчить описание действий...",
          "is_false_positive": false
        }
      ],
      "suggested_rating": "12+",
      "is_problematic": true
    }
  ],
  "total_violations": 10,
  "problematic_scenes_count": 6,
  "problematic_scenes_percentage": 40.0,
  "processing_time_seconds": 35.5,
  "model_used": "cointegrated/rubert-tiny2"
}
```

## 4. GET /api/v1/statistics/{task_id}

**Request:**
```bash
curl -X GET "http://localhost:8000/api/v1/statistics/550e8400-e29b-41d4-a716-446655440000"
```

**Response (200 OK):**
```json
{
  "final_rating": "16+",
  "confidence": 0.85,
  "total_scenes": 15,
  "total_violations": 10,
  "problematic_scenes_count": 6,
  "problematic_scenes_percentage": 40.0,
  "category_summary": {
    "violence": {
      "severity": "Moderate",
      "count": 3,
      "percentage": 13.33
    },
    "profanity": {
      "severity": "Severe",
      "count": 5,
      "percentage": 26.67
    },
    "erotic": {
      "severity": "None",
      "count": 0,
      "percentage": 0
    },
    "alcohol_drugs": {
      "severity": "Mild",
      "count": 2,
      "percentage": 13.33
    },
    "scary": {
      "severity": "None",
      "count": 0,
      "percentage": 0
    }
  },
  "processing_time": 35.5
}
```

## 5. POST /api/v1/feedback

**Request:**
```bash
curl -X POST "http://localhost:8000/api/v1/feedback" \
  -H "Content-Type: application/json" \
  -d '{
    "screenplay_id": "650e8400-e29b-41d4-a716-446655440000",
    "scene_number": 5,
    "violation_id": 0,
    "action": "mark_false_positive",
    "comment": "This is not actually violence"
  }'
```

**Response (200 OK):**
```json
{
  "message": "Feedback applied successfully",
  "report": {
    // Updated report object
  }
}
```

## Типы данных

### AgeRating (enum)
- `"0+"` - Без возрастных ограничений
- `"6+"` - Детям старше 6 лет
- `"12+"` - Детям старше 12 лет
- `"16+"` - Детям старше 16 лет
- `"18+"` - Только для взрослых

### ViolationType (enum)
- `"violence"` - Насилие
- `"profanity"` - Ненормативная лексика
- `"erotic"` - Эротический контент
- `"alcohol_drugs"` - Алкоголь и наркотики
- `"scary"` - Пугающие сцены
- `"other"` - Другое

### SeverityLevel (enum)
- `"None"` - Отсутствует
- `"Mild"` - Легкая степень
- `"Moderate"` - Средняя степень
- `"Severe"` - Тяжелая степень

## Frontend Integration Tips

### 1. Polling для статуса

```javascript
async function pollStatus(taskId) {
  const checkStatus = async () => {
    const response = await fetch(`/api/v1/status/${taskId}`);
    const data = await response.json();

    if (data.status === 'completed') {
      // Загрузить отчет
      const report = await fetch(`/api/v1/report/${taskId}`);
      return await report.json();
    } else if (data.status === 'error') {
      throw new Error(data.message);
    } else {
      // Продолжить polling
      await new Promise(resolve => setTimeout(resolve, 2000));
      return checkStatus();
    }
  };

  return checkStatus();
}
```

### 2. Визуализация рейтинга

```javascript
const ratingColors = {
  '0+': '#4CAF50',   // Зеленый
  '6+': '#8BC34A',   // Светло-зеленый
  '12+': '#FFC107',  // Желтый
  '16+': '#FF9800',  // Оранжевый
  '18+': '#F44336'   // Красный
};

const severityColors = {
  'None': '#E0E0E0',
  'Mild': '#FFF9C4',
  'Moderate': '#FFE082',
  'Severe': '#FF8A80'
};
```

### 3. Timeline визуализация

```javascript
function renderTimeline(scenes) {
  return scenes.map(scene => ({
    sceneNumber: scene.scene_number,
    rating: scene.suggested_rating,
    isProblematic: scene.is_problematic,
    violationsCount: scene.violations.length,
    color: ratingColors[scene.suggested_rating]
  }));
}
```

## Ошибки

### 400 Bad Request
```json
{
  "detail": "Unsupported file format. Supported: ['.pdf', '.docx']"
}
```

### 404 Not Found
```json
{
  "detail": "Task not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```
