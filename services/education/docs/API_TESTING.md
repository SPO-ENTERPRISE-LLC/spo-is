# Проверка работы Education API

Сервис должен быть запущен (см. README). Все команды ниже — `curl` по `http://localhost:8000`.
Swagger UI: http://localhost:8000/docs

## Автоматически

```bash
.services/education/scripts/api_test.sh                          # или: make test
BASE_URL=http://host:8000 ./scripts/api_test.sh
```

Скрипт проходит все эндпоинты, проверяет статусы (200/404/409), дедупликацию файлов
и совпадение скачанного файла с загруженным. Данные создаются с уникальным суффиксом —
запускать можно повторно. Код возврата ненулевой, если что-то упало.

## Вручную, по шагам

Порядок важен: сущности зависят друг от друга через FK.

```bash
API=http://localhost:8000/api/v1
```

### 0. Health

```bash
curl -i http://localhost:8000/health
# 200 {"status":"ok"}
```

### 1. Группа и студент

```bash
curl -X POST $API/students/groups/ -H 'Content-Type: application/json' \
  -d '{"name":"Group A"}'
# {"id":1,"name":"Group A"}

curl -X POST $API/students/ -H 'Content-Type: application/json' \
  -d '{"group_id":1,"corporate_id":"corp-001","name":"Ivan","surname":"Ivanov"}'
# {"id":1,"group_id":1,"corporate_id":"corp-001","name":"Ivan","surname":"Ivanov","last_name":null}

# повтор с тем же corporate_id -> 409
curl -i -X POST $API/students/ -H 'Content-Type: application/json' \
  -d '{"group_id":1,"corporate_id":"corp-001","name":"Petr","surname":"Petrov"}'

curl $API/students/groups/
curl $API/students/
curl $API/students/1
curl $API/students/group/1
curl -i $API/students/999999     # 404
```

### 2. Предмет и работа (work)

```bash
curl -X POST $API/subjects/ -H 'Content-Type: application/json' -d '{"name":"Math"}'

curl -X POST $API/subjects/works/ -H 'Content-Type: application/json' \
  -d '{"subject_id":1,"title":"Homework 1","description":"Задачи 1-5"}'

curl $API/subjects/
curl $API/subjects/1
curl $API/subjects/works/1
curl $API/subjects/works/subject/1
```

### 3. Задание (task) — назначается на группу

```bash
curl -X POST $API/tasks/ -H 'Content-Type: application/json' \
  -d '{"work_id":1,"group_id":1,"starts_at":"2030-01-01T09:00:00Z","ends_at":"2030-01-02T09:00:00Z"}'

curl $API/tasks/
curl $API/tasks/1
curl $API/tasks/work/1
curl $API/tasks/group/1
```

### 4. Файлы

```bash
echo "my answer" > answer.txt
curl -X POST $API/files/ -F "file=@answer.txt;type=text/plain"
# {"id":1,"created_at":"...","name":"answer.txt","mime_type":"text/plain","size_bytes":10,"sha256":"..."}

# тот же контент под другим именем -> вернётся тот же id 
cp answer.txt copy.txt
curl -X POST $API/files/ -F "file=@copy.txt;type=text/plain"

curl $API/files/
curl $API/files/1                                # метаданные
curl -o downloaded.txt $API/files/1/download     # сам файл
diff answer.txt downloaded.txt && echo "файлы совпадают"
```

### 5. Сдача задания (submission)

```bash
curl -X POST $API/tasks/submissions/ -H 'Content-Type: application/json' \
  -d '{"task_id":1,"student_id":1,"submitted_by_user_id":1,"submitted_via":"web","file_id":1}'

# повторная сдача того же task тем же студентом -> 409
curl -i -X POST $API/tasks/submissions/ -H 'Content-Type: application/json' \
  -d '{"task_id":1,"student_id":1,"submitted_by_user_id":1,"submitted_via":"web","file_id":1}'

curl $API/tasks/submissions/
curl $API/tasks/submissions/1
curl $API/tasks/submissions/task/1
curl $API/tasks/submissions/student/1
```

## Ожидаемые коды ответов

| Ситуация                                   | Код |
|--------------------------------------------|-----|
| Успешное создание / получение              | 200 |
| Сущность не найдена (GET по id)            | 404 |
| Дубликат `corporate_id`                    | 409 |
| Повторная сдача (task + student)           | 409 |
| Невалидное тело запроса                    | 422 |
| Несуществующий FK (например `group_id`)    | 500* |

\* Проверка существования родительских сущностей на уровне сервиса пока не сделана —
нарушение FK приходит из БД как необработанная ошибка. Стоит превратить в 404/422.
