"""
Voice Secretary — AI-секретарь через Twilio
Обрабатывает входящие звонки: Whisper STT → Gemini → OpenAI TTS
"""

import os
import asyncio
from datetime import datetime
from typing import Dict, Optional
import tempfile
from pathlib import Path

from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import Response
import httpx
from twilio.twiml.voice_response import VoiceResponse, Gather
import google.generativeai as genai
from openai import AsyncOpenAI

from utils import number_to_words
from notify import notify_call_summary, notify_error


# === Конфигурация ===

app = FastAPI(title="Voice Secretary")

# Twilio
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "")

# AI
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# Telegram
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
OWNER_CHAT_ID = os.getenv("OWNER_CHAT_ID", "")

# Business context
BUSINESS_NAME = os.getenv("BUSINESS_NAME", "наша компания")
BUSINESS_INFO = os.getenv("BUSINESS_INFO", """
Расписание: 10:00-20:00, пн-сб
Адрес: г. Москва, ул. Примерная, д. 1
Телефон: +7 (999) 123-45-67
""")

# Инициализация AI клиентов
genai.configure(api_key=GEMINI_API_KEY)
gemini_model = genai.GenerativeModel("gemini-2.0-flash-exp")
openai_client = AsyncOpenAI(api_key=OPENAI_API_KEY)


# === Хранилище разговоров ===

conversations: Dict[str, Dict] = {}


def get_conversation(call_sid: str) -> Dict:
    """Получить или создать контекст разговора"""
    if call_sid not in conversations:
        conversations[call_sid] = {
            "messages": [],
            "transcript": [],
            "start_time": datetime.now(),
            "caller": None
        }
    return conversations[call_sid]


# === AI функции ===

async def transcribe_audio(audio_url: str) -> Optional[str]:
    """
    Транскрибирует аудио через Whisper API.
    
    Args:
        audio_url: URL аудиофайла от Twilio
    
    Returns:
        Текст транскрипции или None при ошибке
    """
    try:
        # Скачиваем аудио
        async with httpx.AsyncClient() as client:
            response = await client.get(
                audio_url,
                auth=(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
            )
            response.raise_for_status()
            audio_data = response.content
        
        # Сохраняем временно
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp.write(audio_data)
            tmp_path = tmp.name
        
        # Whisper транскрипция
        with open(tmp_path, "rb") as audio_file:
            transcript = await openai_client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                language="ru"
            )
        
        # Удаляем временный файл
        Path(tmp_path).unlink()
        
        return transcript.text
    
    except Exception as e:
        print(f"❌ Ошибка транскрипции: {e}")
        await notify_error(f"Ошибка Whisper: {e}")
        return None


async def generate_response(conversation_history: list, user_message: str) -> str:
    """
    Генерирует ответ через Gemini.
    
    Args:
        conversation_history: история сообщений
        user_message: новое сообщение пользователя
    
    Returns:
        Текст ответа
    """
    
    # Формируем промпт
    system_prompt = f"""Ты AI-секретарь компании "{BUSINESS_NAME}".

Информация о компании:
{BUSINESS_INFO}

Твоя задача:
- Вежливо отвечать на вопросы клиентов
- Предоставлять информацию о расписании, услугах, ценах
- Помогать записаться на услугу (спрашивать имя, желаемое время)
- Если не знаешь ответа — скажи что передашь вопрос специалисту

Важно:
- Отвечай кратко (1-2 предложения)
- Говори естественно, как живой секретарь
- Используй местоимение "мы" от лица компании
- Если клиент хочет записаться — уточни имя и время

История разговора:
"""
    
    for msg in conversation_history:
        role = "Клиент" if msg["role"] == "user" else "Секретарь"
        system_prompt += f"{role}: {msg['content']}\n"
    
    system_prompt += f"\nКлиент: {user_message}\nСекретарь:"
    
    try:
        response = gemini_model.generate_content(system_prompt)
        return response.text.strip()
    
    except Exception as e:
        print(f"❌ Ошибка Gemini: {e}")
        await notify_error(f"Ошибка Gemini: {e}")
        return "Извините, произошла ошибка. Пожалуйста, перезвоните позже."


async def text_to_speech(text: str) -> bytes:
    """
    Преобразует текст в речь через OpenAI TTS.
    
    Args:
        text: текст для озвучки
    
    Returns:
        Аудио в формате MP3 (bytes)
    """
    
    # Преобразуем числа в слова
    text_processed = number_to_words(text, lang="ru")
    
    try:
        response = await openai_client.audio.speech.create(
            model="tts-1",
            voice="nova",  # Женский голос
            input=text_processed,
            speed=1.0
        )
        
        return response.content
    
    except Exception as e:
        print(f"❌ Ошибка TTS: {e}")
        await notify_error(f"Ошибка OpenAI TTS: {e}")
        raise


# === Twilio Webhooks ===

@app.get("/health")
async def health():
    """Health check"""
    return {"status": "ok", "service": "voice-secretary"}


@app.post("/voice/incoming")
async def incoming_call(request: Request, From: str = Form(...), CallSid: str = Form(...)):
    """
    Обработчик входящего звонка от Twilio.
    """
    
    print(f"📞 Входящий звонок от {From}, CallSid: {CallSid}")
    
    # Создаем контекст разговора
    conv = get_conversation(CallSid)
    conv["caller"] = From
    
    # Приветствие
    response = VoiceResponse()
    greeting = f"Здравствуйте! Вы позвонили в {BUSINESS_NAME}. Чем могу помочь?"
    
    # Преобразуем в аудио
    audio_data = await text_to_speech(greeting)
    
    # Сохраняем аудио для Twilio (в продакшене — S3 или CDN)
    # Пока используем <Say>
    response.say(greeting, language="ru-RU", voice="Polly.Tatyana")
    
    # Слушаем ответ пользователя
    gather = Gather(
        input="speech",
        action="/voice/process",
        language="ru-RU",
        speechTimeout="auto",
        timeout=5
    )
    response.append(gather)
    
    # Если нет ответа
    response.say("Я вас не услышала. До свидания!", language="ru-RU")
    response.hangup()
    
    return Response(content=str(response), media_type="application/xml")


@app.post("/voice/process")
async def process_speech(
    request: Request,
    CallSid: str = Form(...),
    SpeechResult: str = Form(None),
    RecordingUrl: str = Form(None)
):
    """
    Обработка распознанной речи.
    """
    
    conv = get_conversation(CallSid)
    
    # Получаем текст (Twilio уже делает STT)
    user_text = SpeechResult
    
    if not user_text:
        # Fallback: используем Whisper если нужно
        if RecordingUrl:
            user_text = await transcribe_audio(RecordingUrl)
        else:
            user_text = "..."
    
    print(f"👤 Клиент сказал: {user_text}")
    
    # Сохраняем в историю
    conv["messages"].append({"role": "user", "content": user_text})
    conv["transcript"].append(f"Клиент: {user_text}")
    
    # Генерируем ответ
    ai_response = await generate_response(conv["messages"], user_text)
    conv["messages"].append({"role": "assistant", "content": ai_response})
    conv["transcript"].append(f"Секретарь: {ai_response}")
    
    print(f"🤖 Ответ AI: {ai_response}")
    
    # Формируем TwiML
    response = VoiceResponse()
    response.say(ai_response, language="ru-RU", voice="Polly.Tatyana")
    
    # Продолжаем слушать
    gather = Gather(
        input="speech",
        action="/voice/process",
        language="ru-RU",
        speechTimeout="auto",
        timeout=5
    )
    response.append(gather)
    
    # Если клиент молчит
    response.say("Если у вас больше нет вопросов, я завершаю звонок. Всего доброго!", language="ru-RU")
    response.hangup()
    
    return Response(content=str(response), media_type="application/xml")


@app.post("/voice/status")
async def call_status(
    request: Request,
    CallSid: str = Form(...),
    CallStatus: str = Form(...),
    CallDuration: int = Form(0)
):
    """
    Webhook статуса звонка (когда звонок завершен).
    """
    
    print(f"📊 Статус звонка {CallSid}: {CallStatus}, длительность: {CallDuration}с")
    
    if CallStatus == "completed" and CallSid in conversations:
        conv = conversations[CallSid]
        
        # Формируем сводку
        transcript_text = "\n".join(conv["transcript"])
        
        # Генерируем краткую сводку через Gemini
        summary_prompt = f"""Ты получил транскрипцию звонка в компанию.

Транскрипция:
{transcript_text}

Напиши краткую сводку (2-3 предложения):
- Что хотел клиент
- Что было сделано/обещано
- Нужны ли дальнейшие действия

Формат: только текст, без заголовков."""

        try:
            summary_response = gemini_model.generate_content(summary_prompt)
            summary = summary_response.text.strip()
        except:
            summary = "Звонок завершен. Подробности в транскрипции."
        
        # Определяем нужны ли действия
        action_needed = None
        if "запис" in transcript_text.lower():
            action_needed = "Подтвердить запись в календаре/CRM"
        
        # Отправляем уведомление в Telegram
        await notify_call_summary(
            caller=conv["caller"],
            duration=CallDuration,
            transcript=transcript_text,
            summary=summary,
            action_needed=action_needed
        )
        
        # Удаляем из памяти
        del conversations[CallSid]
    
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8001))
    uvicorn.run(app, host="0.0.0.0", port=port)
