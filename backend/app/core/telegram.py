# backend/app/core/telegram.py

import httpx

from app.core.config import settings
from app.core.logging import logger

TELEGRAM_API = "https://api.telegram.org/bot"


async def send_message(
    chat_id: str,
    text: str,
) -> None:
    if not settings.TELEGRAM_BOT_TOKEN:
        logger.warning("Telegram: BOT_TOKEN yo'q")
        return

    if not chat_id:
        logger.warning("Telegram: chat_id yo'q")
        return

    url = f"{TELEGRAM_API}{settings.TELEGRAM_BOT_TOKEN}/sendMessage"

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                url,
                json={
                    "chat_id": chat_id,
                    "text": text,
                    "parse_mode": "HTML",
                },
                timeout=10,
            )
            if response.status_code != 200:
                logger.error(
                    f"Telegram: xabar yuborilmadi: "
                    f"chat_id={chat_id} "
                    f"status={response.status_code}"
                )
                return

            logger.info(f"Telegram: xabar yuborildi: chat_id={chat_id}")

    except httpx.TimeoutException:
        logger.error(f"Telegram: timeout: chat_id={chat_id}")
    except Exception as e:
        logger.error(f"Telegram: xato: {str(e)}")


async def send_booking_notification(
    chat_id: str,
    user_name: str,
    user_phone: str,
    message: str,
    preferred_date: str | None,
) -> None:
    text = (
        f"📩 <b>Yangi booking so'rovi!</b>\n\n"
        f"👤 <b>Ism:</b> {user_name}\n"
        f"📞 <b>Telefon:</b> {user_phone}\n"
        f"💬 <b>Muammo:</b> {message}\n"
    )

    if preferred_date:
        text += f"📅 <b>Qulay sana:</b> {preferred_date}\n"

    text += "\nSaytga kirib tasdiqlang yoki rad eting."

    await send_message(chat_id=chat_id, text=text)
