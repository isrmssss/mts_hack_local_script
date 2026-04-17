# LocalScript — AI-агент для генерации Lua-кода

Локальный AI-агент для генерации Lua-кода на основе естественного языка. Работает полностью офлайн без внешних LLM-сервисов.

## Что умеет система

Пользователь описывает задачу на русском или английском языке, а система:
- Генерирует рабочий Lua-код
- Проверяет синтаксическую корректность
- Может задать уточняющие вопросы
- Помогает итеративно улучшать результат

## Как это работает

```
Пользователь → Описание задачи → Локальная LLM → Генерация Lua → Валидация → Результат
```

Главное требование хакатона: **все данные остаются внутри контура**, никаких внешних AI-сервисов.

## Технологии

- **Backend**: Python + FastAPI
- **LLM**: Ollama + llama3.2:3b (4B params, Q4_K_M quantization)
- **Frontend**: React + TypeScript + Vite + TailwindCSS
- **Database**: SQLite (хранение сессий)

## Запуск

### Требования

- Docker + Docker Compose
- GPU с 8GB VRAM (для Ollama)

### Команда

```bash
docker-compose up --build
```

После запуска:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- Ollama: http://localhost:11434

### Первая загрузка модели

```bash
docker exec ollama ollama pull llama3.2:3b
```

Параметры модели (хакатон):
- `num_ctx=4096`
- `num_predict=256`
- `batch=1`, `parallel=1`
- Peak VRAM: ≤8.0 GB

## Структура проекта

```
mts_hack_local_script/
├── backend/           # Python FastAPI приложение
│   ├── src/
│   │   ├── llm/          # Ollama клиент
│   │   ├── pipeline/     # Генерация и валидация
│   │   ├── validators/   # Проверка Lua-кода
│   │   ├── rag/          # База знаний
│   │   └── api/          # REST API
│   └── config/           # System prompts
├── frontend/          # React приложение
│   └── src/
│       ├── pages/        # Chat, Dashboard, Settings
│       ├── components/   # UI компоненты
│       └── store/       # Zustand стейт
└── docker-compose.yml
```

## API

`POST /generate` — сгенерировать код по описанию

```json
{
  "prompt": "Функция factorial(n) для n >= 0"
}
```

Ответ:
```json
{
  "code": "function factorial(n)\n  if n <= 1 then return 1 end\n  return n * factorial(n - 1)\nend"
}
```

## Ограничения хакатона

- ✅ Работает локально без внешних LLM
- ✅ Модель ≤8GB VRAM
- ✅ Генерация на русском/английском
- ✅ Валидация Lua-кода
- ❌ Запрещены External AI (OpenAI, Anthropic и т.д.)