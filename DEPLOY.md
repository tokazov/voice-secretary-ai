# 🚀 Deployment Guide

## Railway Deployment (Recommended)

### Step 1: Подготовка

1. Убедитесь что у вас есть аккаунт на [Railway.app](https://railway.app)
2. Установите Railway CLI (опционально):
   ```bash
   npm install -g @railway/cli
   railway login
   ```

### Step 2: Deploy через GitHub

1. **Создайте репозиторий** на GitHub
2. **Загрузите код**:
   ```bash
   cd voice_secretary
   git init
   git add .
   git commit -m "Initial commit: AI Voice Secretary v2.0"
   git remote add origin https://github.com/yourusername/voice-secretary.git
   git push -u origin main
   ```

3. **В Railway:**
   - New Project → Deploy from GitHub repo
   - Выберите репозиторий
   - Railway автоматически обнаружит `Dockerfile`

### Step 3: Environment Variables

В Railway Dashboard → Variables, добавьте:

```bash
# Required
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token
GEMINI_KEY=AIzaxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
OPENAI_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
OWNER_CHAT_ID=123456789
COMPANY_NAME=AI Centers

# Railway auto-sets PORT, but you can override:
PORT=8080
```

**Опционально:**
```bash
BASE_URL=https://your-app.railway.app
RECORDINGS_DIR=/app/recordings
KNOWLEDGE_BASE="Your knowledge base here..."
```

### Step 4: Deploy!

Railway автоматически:
- ✅ Соберёт Docker image
- ✅ Запустит контейнер
- ✅ Выдаст публичный URL (например: `https://ai-secretary-production.railway.app`)

### Step 5: Twilio Webhook Configuration

1. Перейдите в [Twilio Console](https://console.twilio.com/)
2. **Phone Numbers → Manage → Active Numbers**
3. Выберите ваш номер
4. **Voice Configuration:**

   **A CALL COMES IN:**
   - Webhook
   - `https://your-app.railway.app/incoming`
   - HTTP POST

   **CALL STATUS CHANGES:**
   - Webhook
   - `https://your-app.railway.app/status`
   - HTTP POST

5. Save

### Step 6: Test!

**Позвоните на ваш Twilio номер** — секретарь должен ответить!

Проверьте:
- ✅ Голосовой ответ секретаря
- ✅ Распознавание вашей речи
- ✅ AI генерирует корректные ответы
- ✅ Числа произносятся правильно
- ✅ Telegram уведомление пришло после звонка

---

## Alternative: Deploy через Railway CLI

```bash
cd voice_secretary
railway init
railway up
railway variables set TWILIO_ACCOUNT_SID=ACxxxxx
railway variables set TWILIO_AUTH_TOKEN=xxxxx
railway variables set GEMINI_KEY=AIzaxxxxx
railway variables set OPENAI_KEY=sk-xxxxx
railway variables set BOT_TOKEN=123456:ABCxxx
railway variables set OWNER_CHAT_ID=123456789
railway variables set COMPANY_NAME="AI Centers"
railway open
```

---

## Monitoring & Logs

### Railway Dashboard
- **Logs**: Railway → Deployments → Logs
- **Metrics**: CPU, Memory, Network
- **Health Check**: Automatic via `/health`

### Health Check
```bash
curl https://your-app.railway.app/health
```

Response:
```json
{
  "status": "ok",
  "service": "AI Voice Secretary — AI Centers",
  "active_calls": 0,
  "cached_responses": 5
}
```

### View Logs
```bash
railway logs
```

---

## Troubleshooting

### ❌ "Webhook timeout"
**Причина:** Gemini или OpenAI API медленно отвечают

**Решение:**
- Проверьте что используется Gemini Flash (не Pro)
- Проверьте регион Railway (должен быть US-West для быстрого доступа к API)
- Увеличьте timeout в Twilio (max 15 сек)

### ❌ "Telegram notifications not working"
**Причина:** Неверный BOT_TOKEN или OWNER_CHAT_ID

**Решение:**
1. Проверьте токен через `curl`:
   ```bash
   curl https://api.telegram.org/bot<BOT_TOKEN>/getMe
   ```
2. Получите chat_id:
   - Напишите боту любое сообщение
   - Откройте: `https://api.telegram.org/bot<BOT_TOKEN>/getUpdates`
   - Найдите `"chat":{"id":123456789}`

### ❌ "Number-to-words не работает"
**Причина:** Возможно баг в regex

**Решение:**
- Протестируйте локально: `python3 demo.py`
- Проверьте логи Railway: должно быть "TTS done: X bytes"
- Если нужно — отключите number_to_words временно (закомментируйте вызов в `text_to_speech`)

### ❌ "High latency (>5 sec)"
**Причина:** Кеш не работает или медленный TTS

**Решение:**
1. Проверьте кеш: `curl https://your-app.railway.app/health`
   - `cached_responses` должно быть > 0
2. Проверьте логи: "Cache hit for..." должен появляться
3. Используйте `tts-1` (не `tts-1-hd`) — быстрее

---

## Scaling

Railway автоматически масштабирует по нагрузке.

**Рекомендации:**
- **Small traffic** (< 100 calls/day): Railway Hobby plan ($5/mo)
- **Medium traffic** (100-1000 calls/day): Railway Pro plan ($20/mo)
- **High traffic** (> 1000 calls/day): Railway Team plan + Redis cache

---

## Backup & Recordings

**Recordings** сохраняются в `/app/recordings/` (JSON транскрипты).

**⚠️ Внимание**: В Railway контейнеры эфемерные — recordings удалятся при redeploy.

**Решение:**
1. **Railway Volume**: примонтируйте persistent volume
2. **S3/Cloud Storage**: отправляйте recordings в S3 после завершения звонка
3. **Database**: сохраняйте в PostgreSQL вместо JSON

---

## Updates

**GitHub → Railway** (auto-deploy):
```bash
git add .
git commit -m "Updated knowledge base"
git push origin main
# Railway автоматически задеплоит
```

**Manual redeploy**:
```bash
railway up --detach
```

---

## Security Checklist

- [ ] Twilio webhook signature validation (TODO в коде)
- [ ] HTTPS only (Railway обеспечивает автоматически)
- [ ] Environment variables (не хардкодить ключи)
- [ ] Rate limiting (Twilio обеспечивает)
- [ ] Access logs (Railway Logs)

---

## Cost Estimate

**Примерная стоимость на 100 звонков в месяц:**

| Service | Cost |
|---------|------|
| Railway hosting | $5/mo (Hobby) |
| Twilio phone number | $1/mo |
| Twilio calls (100 × 2 min) | ~$4 |
| OpenAI Whisper STT | ~$1.20 |
| OpenAI TTS | ~$6 |
| Gemini API | FREE (15 req/min) |
| **TOTAL** | **~$17/mo** |

**При 1000 звонков/месяц:**
- Hosting: $20 (Pro)
- Twilio: $40
- Whisper: $12
- TTS: $60
- **TOTAL: ~$132/mo**

---

Готово! 🎉

Если возникли вопросы — проверьте Railway logs или Telegram: @ai_centers_hub_bot
