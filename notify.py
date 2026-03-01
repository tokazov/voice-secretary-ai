"""
Telegram уведомления после звонков
"""

import os
import asyncio
from typing import Dict, Optional
from datetime import datetime
import aiohttp


BOT_TOKEN = os.getenv("BOT_TOKEN", "")
OWNER_CHAT_ID = os.getenv("OWNER_CHAT_ID", "")


async def send_telegram_message(
    text: str,
    chat_id: Optional[str] = None,
    parse_mode: str = "HTML"
) -> bool:
    """
    Отправляет сообщение в Telegram через Bot API.
    
    Args:
        text: текст сообщения
        chat_id: ID чата (по умолчанию OWNER_CHAT_ID)
        parse_mode: режим форматирования (HTML, Markdown)
    
    Returns:
        True если успешно, False если ошибка
    """
    if not BOT_TOKEN:
        print("⚠️  BOT_TOKEN не установлен")
        return False
    
    target_chat_id = chat_id or OWNER_CHAT_ID
    if not target_chat_id:
        print("⚠️  OWNER_CHAT_ID не установлен")
        return False
    
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": target_chat_id,
        "text": text,
        "parse_mode": parse_mode
    }
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(url, json=payload) as response:
                if response.status == 200:
                    print(f"✅ Уведомление отправлено в Telegram (chat_id={target_chat_id})")
                    return True
                else:
                    error = await response.text()
                    print(f"❌ Ошибка Telegram API: {response.status} - {error}")
                    return False
    except Exception as e:
        print(f"❌ Ошибка при отправке в Telegram: {e}")
        return False


async def notify_call_summary(
    caller: str,
    duration: int,
    transcript: str,
    summary: str,
    action_needed: Optional[str] = None
):
    """
    Отправляет сводку по звонку владельцу.
    
    Args:
        caller: номер звонящего
        duration: длительность звонка в секундах
        transcript: транскрипция разговора
        summary: краткая сводка (от AI)
        action_needed: требуемые действия (опционально)
    """
    
    # Форматируем время
    timestamp = datetime.now().strftime("%d.%m.%Y %H:%M")
    duration_str = f"{duration // 60}м {duration % 60}с" if duration >= 60 else f"{duration}с"
    
    # Формируем сообщение
    message = f"""
📞 <b>Новый звонок</b>

<b>От:</b> {caller}
<b>Время:</b> {timestamp}
<b>Длительность:</b> {duration_str}

<b>Краткая сводка:</b>
{summary}
"""
    
    if action_needed:
        message += f"\n<b>⚠️ Требуется действие:</b>\n{action_needed}"
    
    message += f"\n\n<b>📝 Транскрипция:</b>\n<code>{transcript[:500]}</code>"
    if len(transcript) > 500:
        message += "..."
    
    await send_telegram_message(message)


async def notify_error(error_message: str, context: Optional[Dict] = None):
    """
    Отправляет уведомление об ошибке.
    
    Args:
        error_message: описание ошибки
        context: дополнительный контекст (словарь)
    """
    
    message = f"🚨 <b>Ошибка в Voice Secretary</b>\n\n{error_message}"
    
    if context:
        message += "\n\n<b>Контекст:</b>\n"
        for key, value in context.items():
            message += f"• {key}: {value}\n"
    
    await send_telegram_message(message)


async def notify_test():
    """Тестовое уведомление"""
    await send_telegram_message(
        "🤖 <b>Voice Secretary запущен</b>\n\n"
        "Бот готов принимать звонки через Twilio."
    )


# CLI для тестирования
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        print("Отправка тестового уведомления...")
        asyncio.run(notify_test())
    else:
        # Демо уведомления
        asyncio.run(notify_call_summary(
            caller="+79991234567",
            duration=45,
            transcript="Здравствуйте, я хотел бы записаться на процедуру. Когда у вас есть свободное время? Отлично, записывайте меня на завтра в 15:00.",
            summary="Клиент хочет записаться на процедуру. Записан на завтра в 15:00.",
            action_needed="Подтвердить запись в CRM"
        ))
