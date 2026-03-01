# Voice Secretary — AI-секретарь через Twilio

Голосовой AI-ассистент для приема входящих звонков:
- **Twilio** — телефония
- **Whisper** (OpenAI) — Speech-to-Text
- **Gemini 2.0 Flash** — диалог и понимание контекста
- **OpenAI TTS** — Text-to-Speech
- **Telegram Bot API** — уведомления владельцу

## Возможности

✅ Принимает звонки и ведет диалог  
✅ Отвечает на вопросы о компании (расписание, услуги, цены)  
✅ Помогает записаться на услугу  
✅ Преобразует числа в слова для правильного произношения  
✅ Отправляет summary в Telegram после звонка  

## Архитектура

```
Звонок → Twilio → FastAPI webhook → 
  Twilio STT (ru-RU) → 
  Gemini (генерация ответа) → 
  OpenAI TTS + number_to_words → 
  Twilio (воспроизведение) →
  Конец звонка → Telegram уведомление
```

## Установка

```bash
pip install -r requirements.txt
```

## Настройка Twilio

1. Купить номер в Twilio Console
2. В настройках номера → Voice Configuration:
   - **A CALL COMES IN**: Webhook → `https://your-domain.com/voice/incoming` (HTTP POST)
   - **CALL STATUS CHANGES**: Webhook → `https://your-domain.com/voice/status` (HTTP POST)

## Переменные окружения

```bash
# Twilio
TWILIO_ACCOUNT_SID=your_account_sid_here
TWILIO_AUTH_TOKEN=your_auth_token

# AI
GEMINI_API_KEY=your_gemini_key
OPENAI_API_KEY=your_openai_key

# Telegram уведомления
BOT_TOKEN=your_telegram_bot_token
OWNER_CHAT_ID=your_telegram_chat_id

# Бизнес-контекст
BUSINESS_NAME="Салон красоты 'Гармония'"
BUSINESS_INFO="Расписание: 10:00-20:00, пн-сб\nАдрес: Москва, ул. Примерная 1\nТелефон: +7 999 123-45-67"

# Сервер
PORT=8001
```

## Запуск

### Локально

```bash
uvicorn app:app --reload --port 8001
```

### Docker

```bash
docker build -t voice-secretary .
docker run -p 8001:8001 \
  -e TWILIO_ACCOUNT_SID="ACa97ba..." \
  -e TWILIO_AUTH_TOKEN="..." \
  -e GEMINI_API_KEY="..." \
  -e OPENAI_API_KEY="..." \
  -e BOT_TOKEN="..." \
  -e OWNER_CHAT_ID="..." \
  voice-secretary
```

## Deploy на Railway

```bash
railway init
railway up
railway variables set TWILIO_ACCOUNT_SID=ACa97ba...
railway variables set TWILIO_AUTH_TOKEN=...
# ... остальные переменные
```

В Railway настройках:
- **Start Command**: `uvicorn app:app --host 0.0.0.0 --port $PORT`
- **Health Check Path**: `/health`

## Использование

### Тестирование number_to_words

```bash
python utils.py
```

### Тестирование Telegram уведомлений

```bash
python notify.py test
```

### API Endpoints

- `GET /health` — health check
- `POST /voice/incoming` — webhook входящего звонка (Twilio)
- `POST /voice/process` — обработка речи пользователя
- `POST /voice/status` — статус звонка (для уведомлений)

## Структура проекта

```
voice_secretary/
├── app.py              # FastAPI + Twilio webhooks
├── utils.py            # number_to_words (числа → слова)
├── notify.py           # Telegram уведомления
├── requirements.txt
├── Dockerfile
└── README.md
```

## Как работает number_to_words

```python
from utils import number_to_words

text = "Наш адрес: улица Ленина 25, телефон 595209885"
result = number_to_words(text, lang="ru")
# "Наш адрес: улица Ленина двадцать пять, 
#  телефон пять девять пять два ноль девять восемь восемь пять"
```

## Пример уведомления в Telegram

```
📞 Новый звонок

От: +79991234567
Время: 01.03.2026 10:35
Длительность: 1м 23с

Краткая сводка:
Клиент спросил о расписании и записался на процедуру на завтра в 15:00.

⚠️ Требуется действие:
Подтвердить запись в календаре/CRM

📝 Транскрипция:
Клиент: Здравствуйте, я хотел бы узнать когда вы работаете...
```

## Troubleshooting

### Ошибка "Invalid authentication data" в Twilio webhook

Убедись что в Twilio настроен правильный webhook URL (должен быть публичный HTTPS).

### Плохое качество распознавания речи

Twilio STT работает неплохо, но если нужно лучше:
- Раскомментируй Whisper транскрипцию в `process_speech`
- Добавь `RecordingUrl` в Gather параметры

### Telegram уведомления не приходят

Проверь:
```bash
curl https://api.telegram.org/bot<BOT_TOKEN>/getMe
curl https://api.telegram.org/bot<BOT_TOKEN>/sendMessage \
  -d "chat_id=<OWNER_CHAT_ID>" \
  -d "text=Test"
```

## Roadmap

- [ ] Интеграция с CRM (автоматическая запись клиентов)
- [ ] Поддержка английского языка
- [ ] WebSocket для real-time мониторинга
- [ ] Dashboard с историей звонков
- [ ] Анализ тональности разговора

## Лицензия

MIT
