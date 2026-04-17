# backend/app/core/bot.py

from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

from app.core.config import settings
from app.core.logging import logger

# --- Bot va Dispatcher ---
bot        = Bot(token=settings.TELEGRAM_BOT_TOKEN)
storage    = MemoryStorage()
dispatcher = Dispatcher(storage=storage)
router     = Router()
dispatcher.include_router(router)


# --- FSM States ---
class ConfirmBookingStates(StatesGroup):
    waiting_date     = State()
    waiting_time     = State()
    waiting_location = State()
    waiting_room     = State()
    waiting_confirm  = State()


# --- Booking xabar yuborish ---
async def send_booking_to_operator(
    booking_id: str,
    first_name: str,
    last_name: str,
    phone: str,
    purpose: str,
    specialist_name: str,
) -> None:
    if not settings.OPERATOR_CHAT_ID:
        logger.warning("Bot: OPERATOR_CHAT_ID yo'q")
        return

    text = (
        f"📩 <b>Yangi so'rov!</b>\n\n"
        f"👤 <b>Ism:</b> {first_name} {last_name}\n"
        f"📞 <b>Tel:</b> {phone}\n"
        f"👨‍⚕️ <b>Mutaxassis:</b> {specialist_name}\n"
        f"🎯 <b>Maqsad:</b> {purpose}\n"
    )

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="✅ Tasdiqlash",
                callback_data=f"confirm_{booking_id}"
            ),
            InlineKeyboardButton(
                text="❌ Rad etish",
                callback_data=f"cancel_{booking_id}"
            ),
        ]
    ])

    await bot.send_message(
        chat_id=settings.OPERATOR_CHAT_ID,
        text=text,
        reply_markup=keyboard,
        parse_mode="HTML",
    )
    logger.info(f"Bot: operator ga xabar yuborildi: booking_id={booking_id}")


# --- Faol bookinglar ---
async def send_active_bookings(bookings: list) -> None:
    if not bookings:
        await bot.send_message(
            chat_id=settings.OPERATOR_CHAT_ID,
            text="📋 Hozirda faol uchrashuvlar yo'q",
        )
        return

    for booking in bookings:
        text = (
            f"📅 <b>Faol uchrashuv</b>\n\n"
            f"👤 {booking.first_name} {booking.last_name}\n"
            f"📞 {booking.phone}\n"
            f"📅 {booking.confirmed_date}\n"
            f"⏰ {booking.confirmed_time}\n"
            f"📍 {booking.location}\n"
            f"🚪 Xona: {booking.room_number}\n"
        )
        await bot.send_message(
            chat_id=settings.OPERATOR_CHAT_ID,
            text=text,
            parse_mode="HTML",
        )


# --- Tasdiqlash handler ---
@router.callback_query(F.data.startswith("confirm_"))
async def confirm_booking(
    callback: CallbackQuery,
    state: FSMContext,
) -> None:
    booking_id = callback.data.split("_")[1]
    await state.update_data(booking_id=booking_id)

    await callback.message.answer(
        "📅 Sanani kiriting:\nMasalan: 20-fevral"
    )
    await state.set_state(ConfirmBookingStates.waiting_date)
    await callback.answer()


# --- Rad etish handler ---
@router.callback_query(F.data.startswith("cancel_"))
async def cancel_booking(
    callback: CallbackQuery,
) -> None:
    booking_id = callback.data.split("_")[1]

    from app.core.database import AsyncSessionLocal
    from app.bookings import repository as booking_repo

    async with AsyncSessionLocal() as db:
        booking = await booking_repo.get_by_id(booking_id, db)
        if booking:
            booking.cancel()
            await db.commit()

    await callback.message.answer(
        f"❌ So'rov rad etildi: {booking_id}"
    )
    logger.info(f"Bot: booking rad etildi: {booking_id}")
    await callback.answer()


# --- Sana ---
@router.message(ConfirmBookingStates.waiting_date)
async def process_date(
    message: Message,
    state: FSMContext,
) -> None:
    await state.update_data(confirmed_date=message.text)
    await message.answer("⏰ Vaqtni kiriting:\nMasalan: 14:00")
    await state.set_state(ConfirmBookingStates.waiting_time)


# --- Vaqt ---
@router.message(ConfirmBookingStates.waiting_time)
async def process_time(
    message: Message,
    state: FSMContext,
) -> None:
    await state.update_data(confirmed_time=message.text)
    await message.answer("📍 Manzilni kiriting:")
    await state.set_state(ConfirmBookingStates.waiting_location)


# --- Manzil ---
@router.message(ConfirmBookingStates.waiting_location)
async def process_location(
    message: Message,
    state: FSMContext,
) -> None:
    await state.update_data(location=message.text)
    await message.answer("🚪 Xona raqamini kiriting:")
    await state.set_state(ConfirmBookingStates.waiting_room)


# --- Xona ---
@router.message(ConfirmBookingStates.waiting_room)
async def process_room(
    message: Message,
    state: FSMContext,
) -> None:
    await state.update_data(room_number=message.text)
    data = await state.get_data()

    # Tasdiqlash so'rash
    text = (
        f"✅ <b>Ma'lumotlarni tasdiqlang:</b>\n\n"
        f"📅 Sana: {data['confirmed_date']}\n"
        f"⏰ Vaqt: {data['confirmed_time']}\n"
        f"📍 Manzil: {data['location']}\n"
        f"🚪 Xona: {data['room_number']}\n"
    )

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Ha", callback_data="final_confirm"),
            InlineKeyboardButton(text="❌ Yo'q", callback_data="final_cancel"),
        ]
    ])

    await message.answer(text, reply_markup=keyboard, parse_mode="HTML")
    await state.set_state(ConfirmBookingStates.waiting_confirm)


# --- Final tasdiqlash ---
@router.callback_query(F.data == "final_confirm")
async def final_confirm(
    callback: CallbackQuery,
    state: FSMContext,
) -> None:
    data = await state.get_data()

    from datetime import date, time
    from app.core.database import AsyncSessionLocal
    from app.bookings import repository as booking_repo

    async with AsyncSessionLocal() as db:
        booking = await booking_repo.get_by_id(data["booking_id"], db)
        if booking:
            # Sana va vaqtni parse qilish
            confirmed_date = data["confirmed_date"]
            confirmed_time = data["confirmed_time"]

            booking.confirm(
                confirmed_date=confirmed_date,
                confirmed_time=confirmed_time,
                location=data["location"],
                room_number=data["room_number"],
            )
            await db.commit()

    await callback.message.answer(
        "✅ Uchrashuv tasdiqlandi! User saytda ko'radi."
    )
    logger.info(f"Bot: booking tasdiqlandi: {data['booking_id']}")
    await state.clear()
    await callback.answer()


# --- Faol uchrashuvlar buyrug'i ---
@router.message(Command("active"))
async def show_active_bookings(message: Message) -> None:
    from app.core.database import AsyncSessionLocal
    from app.bookings import repository as booking_repo

    async with AsyncSessionLocal() as db:
        bookings = await booking_repo.get_confirmed_bookings(db)
        await send_active_bookings(bookings)

    logger.info("Bot: faol uchrashuvlar ko'rsatildi")
