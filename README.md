# NLP Lab — шаблон FastAPI и Vue

[Запуск](#запуск) · [Новый эндпойнт](#новый-эндпойнт) · [Новая группа](#новая-группа) · [Фронтенд](#фронтенд)

В [backend](backend/) и [frontend](frontend/) лежит самостоятельный шаблон приложения для работы с текстом и документами. Для запуска не нужны модели, ключи API, база данных и окружение лекций.

## Запуск

Выберите один из двух способов запуска. Оба используют порт `3000` для [фронтенда](http://localhost:3000) и `3001` для [FastAPI](http://127.0.0.1:3001/docs).

### Docker Compose

Установите и запустите Docker с Compose. В каталоге шаблона (`front_back_template/`) выполните

```sh
docker compose up --build --wait
```

[Compose](compose.yaml) соберёт [FastAPI](backend/Dockerfile) и [фронтенд](frontend/Dockerfile), дождётся готовности сервисов и оставит их работать в фоне. Откройте [песочницу](http://localhost:3000). Python и Node.js на хосте для этого не нужны.

После изменения кода повторите команду сборки и запуска. Для просмотра состояния, логов и остановки используйте

```sh
docker compose ps
docker compose logs -f
docker compose down
```

Выйти из просмотра логов можно через Ctrl+C. Порты опубликованы только на локальном компьютере. Внутри сети Compose [Nginx](frontend/nginx.conf) отдаёт собранный фронтенд и пересылает запросы к API и Swagger на `backend:3001`.

### Локальная разработка с автоперезагрузкой

Понадобятся Python 3.12+, [uv](https://docs.astral.sh/uv/) и Node.js 22.12+ с npm. Откройте два терминала в каталоге шаблона. Для предпросмотра сборки на порту `3002` выполните `npm run build && npm run preview` в `frontend/`.

**1. FastAPI**

```sh
cd backend
uv sync --locked
uv run python -m app
```

**2. Vue 3 + TypeScript + Vite**

```sh
cd frontend
npm ci
npm run dev
```

## Проверка работы

Откройте [песочницу](http://localhost:3000), нажмите «Вставить пример» и «Отправить». Для отправки с клавиатуры используйте Ctrl+Enter или ⌘+Enter. На вкладке «Документы» выберите файлы или перетащите их в форму. История хранит 10 последних успешных запросов и ответов в памяти вкладки до перезагрузки. Для документов в историю попадают только имена и результаты.

[Swagger UI](http://127.0.0.1:3001/docs) позволяет проверить API отдельно от фронтенда. Общий префикс `/api/v1` задан в [main.py](backend/app/main.py).

| Метод и путь | Вход | Результат |
| --- | --- | --- |
| `GET /api/v1/health` | — | `{"status":"ok"}` |
| `POST /api/v1/text/analyze` | JSON с полем `text`, до 10 000 символов | Число символов, слов, уникальных слов и пять самых частых слов |
| `POST /api/v1/documents/upload` | `multipart/form-data`, поле `files` для каждого файла | Имя, размер в байтах и SHA-256 каждого документа |

Поддерживаются TXT, MD, PDF и DOCX. За запрос можно отправить до пяти непустых файлов по 10 МиБ. Пример проверяет расширение и размер, читает файлы для подсчёта SHA-256 и не сохраняет их после запроса. Извлечение текста из документов и вызов модели можно добавить в `backend/app/services/`.

Примеры из каталога шаблона при работающем FastAPI

```sh
curl http://127.0.0.1:3001/api/v1/text/analyze \
  -H 'Content-Type: application/json' -d '{"text":"Привет, мир! Привет!"}'

curl http://127.0.0.1:3001/api/v1/documents/upload -F 'files=@README.md'
```

## Новый эндпойнт

Для операции в существующей группе достаточно добавить функцию в её модуль. Например, в конец [text.py](backend/app/api/v1/text.py) добавьте обработчик, который убирает лишние пробелы и переносы строк.

```python
@router.post("/normalize")
def normalize(payload: TextRequest) -> dict[str, str]:
    return {"text": " ".join(payload.text.split())}
```

Маршрут `POST /api/v1/text/normalize` появится в Swagger автоматически. Префикс `/text` и тег документации уже заданы в `APIRouter`. Схема `TextRequest` проверяет входные данные, а аннотация возвращаемого типа задаёт схему ответа. Обработку, которую нужно переиспользовать или тестировать отдельно, выносите в сервис по образцу [services/text.py](backend/app/services/text.py).

Для проверки добавьте в [test_api.py](backend/tests/test_api.py) тест с готовой фикстурой `client`.

```python
def test_normalize(client):
    response = client.post("/api/v1/text/normalize", json={"text": "  Раз   два "})
    assert response.status_code == 200
    assert response.json() == {"text": "Раз два"}
```

## Новая группа

1. Создайте `backend/app/api/v1/models.py`. Укажите префикс группы и тег для Swagger.

```python
from fastapi import APIRouter

router = APIRouter(prefix="/models", tags=["models"])


@router.get("/available")
def available() -> list[str]:
    return ["demo"]
```

2. В [router.py](backend/app/api/v1/router.py) добавьте `models` к импорту, а рядом с остальными группами вызовите `include_router`.

```python
from app.api.v1 import documents, models, text

# После создания router = APIRouter()
router.include_router(models.router)
```

3. Откройте [GET /api/v1/models/available](http://127.0.0.1:3001/api/v1/models/available). Ожидаемый ответ — `["demo"]`. Менять `main.py` для новой группы не требуется.

## Фронтенд

Чтобы подключить `/text/normalize` из примера выше, добавьте одну строку в массив `textActions` в [api.ts](frontend/src/api.ts).

```ts
{ label: 'Убрать лишние пробелы', url: base + '/text/normalize' },
```

Когда в массиве больше одного действия, над полем появится выбор операции. Форма отправляет `{"text":"..."}` и показывает любой JSON-ответ.

| Что меняете | Где менять |
| --- | --- |
| URL, тело запроса, обработку ошибок | [api.ts](frontend/src/api.ts). Для файлов используйте `FormData` по примеру `sendDocuments`. Браузер сам задаст заголовок `Content-Type` с границей частей |
| Поля формы, вкладки, отправку, историю | [App.vue](frontend/src/App.vue). Для отдельной формы создайте компонент в `src/components/`, привяжите данные через `v-model` и добавьте обработку в `ready`, `clear` и `submit` |
| Выбор, удаление и перетаскивание файлов | [DocumentInput.vue](frontend/src/components/DocumentInput.vue). При изменении лимитов обновите и [серверную проверку](backend/app/api/v1/documents.py) |
| Вывод результата, загрузку и ошибки | [ResponsePanel.vue](frontend/src/components/ResponsePanel.vue) |
| Общие стили и цвета | [style.css](frontend/src/style.css) |

В режиме разработки [Vite](frontend/vite.config.ts) проксирует `/api`, `/docs` и `/openapi.json` на FastAPI. Порт локального API задаётся в [`__main__.py`](backend/app/__main__.py) и в адресе `backend` в конфигурации Vite. Чтобы изменить внешний порт контейнера, поменяйте только порт хоста в [compose.yaml](compose.yaml), например `127.0.0.1:3010:3000` для фронтенда.

Шаблон рассчитан на локальную работу без авторизации. В Docker [Nginx](frontend/nginx.conf) ограничивает тело запроса до 51 МиБ с учётом служебных данных multipart. При прямом обращении к FastAPI на порту `3001` действуют проверки обработчика после разбора multipart.

## Проверки

Из каталога шаблона

```sh
(cd backend && uv run pytest -q && uv run ruff check && uv run ruff format --check)
(cd frontend && npm run build)
```

Первая команда запускает тесты без отдельного сервера, проверяет код и форматирование. Вторая проверяет типы TypeScript и собирает фронтенд. Для воспроизводимой установки храните в Git оба файла фиксации зависимостей — `backend/uv.lock` и `frontend/package-lock.json`.
