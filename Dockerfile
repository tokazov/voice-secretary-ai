FROM python:3.11-slim

WORKDIR /app

# Установка зависимостей
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем код
COPY . .

# Переменные окружения (переопределяются при деплое)
ENV PORT=8001
ENV TWILIO_ACCOUNT_SID=""
ENV TWILIO_AUTH_TOKEN=""
ENV GEMINI_API_KEY=""
ENV OPENAI_API_KEY=""
ENV BOT_TOKEN=""
ENV OWNER_CHAT_ID=""
ENV BUSINESS_NAME="AI Centers"
ENV BUSINESS_INFO="Расписание: 10:00-20:00"

EXPOSE 8001

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8001"]
