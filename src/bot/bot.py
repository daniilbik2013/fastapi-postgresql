import asyncio
import os
import re
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery, FSInputFile
from dotenv import load_dotenv
from src.db import OrderRepository
from src.bot.keyboards.keyboards import admin_menu, main_menu, menu_back
from src.db.core.db_config import async_session
from src.main_configs.logger import logger

load_dotenv()

TOKEN = os.getenv("TOKEN_TELEGRAM")
ADMIN_ID = int(os.getenv("ADMIN_ID", 0))

bot = Bot(token=TOKEN)
dp = Dispatcher()

class OrderForm(StatesGroup):
    name = State()
    phone = State()
    title = State()
    description = State()

@dp.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    is_admin = message.chat.id == ADMIN_ID
    caption = "AstroWeb - Telegram ассистент нашей команды специализирующуюся на разработке высоконагруженных веб сайтов и приложений"
    markup = admin_menu() if is_admin else main_menu()
    
    try:
        photo = FSInputFile("src/bot/icons/logo.jpg")
        await message.answer_photo(photo=photo, caption=caption, reply_markup=markup)
    except FileNotFoundError:
        await message.answer(caption, reply_markup=markup)
        logger.warning("Логотип не загрузился")

@dp.callback_query()
async def call(callback: CallbackQuery, state: FSMContext):
    data = callback.data
    
    if data == "what":
        await callback.message.answer("В данном боте от AstroWeb вы можете отправить свой заказ с ТЗ. После отправки с вами свяжутся для обсуждения бюджета, стека, сроков и детального описания", reply_markup=main_menu())
        await callback.answer()
    
    elif data == "back":
        await callback.message.delete()
        is_admin = callback.message.chat.id == ADMIN_ID
        markup = admin_menu() if is_admin else main_menu()
        await message.answer("AstroWeb - Telegram ассистент нашей команды специализирующуюся на разработке высоконагруженных веб сайтов и приложений", reply_markup=markup)
    
    elif data == "send":
        await state.set_state(OrderForm.name)
        await callback.message.answer("Шаг 1 из 4. Отправь свое имя в пределах 30 символов", reply_markup=menu_back())
        await callback.answer()

@dp.message(OrderForm.name)
async def process_name(message: Message, state: FSMContext):
    if not message.text or len(message.text) > 30:
        await message.answer("Имя должно быть не более 30 символов и не быть пустым")
        return
    await state.update_data(name=message.text)
    await state.set_state(OrderForm.phone)
    await message.answer("Шаг 2 из 4. Отправь свой номер телефона в пределах 20 символов. Пример 8 999 999 99 99")

@dp.message(OrderForm.phone)
async def process_phone(message: Message, state: FSMContext):
    clean_phone = re.sub(r"[^\d+]", "", message.text or "")
    if not clean_phone or len(clean_phone) > 20:
        await message.answer("Номер телефона должен содержать не более 20 символов и не должен быть пустым")
        return
    await state.update_data(phone=clean_phone)
    await state.set_state(OrderForm.title)
    await message.answer("Шаг 3 из 4. Отправь краткое название заказа в пределах 80 символов")

@dp.message(OrderForm.title)
async def process_title(message: Message, state: FSMContext):
    if not message.text or len(message.text) > 80:
        await message.answer("Название заказа должно содержать не более 80 символов и не должно быть пустым")
        return
    await state.update_data(title=message.text)
    await state.set_state(OrderForm.description)
    await message.answer("Шаг 4 из 4. Отправь описание заказа в пределах 500 символов")

@dp.message(OrderForm.description)
async def process_decsription(message: Message, state: FSMContext):
    if not message.text or len(message.text) > 500:
        await message.answer("Описание заказа должно содержать не более 500 символов и не должно быть пустым")
        return
    await state.update_data(description=message.text)
    
    data = await state.get_data()
    chat_id = message.chat.id
    username = message.from_user.username or "Без username"
    async with async_session() as session:
        repo = OrderRepository(session)
        create_order = await repo.create_order(
            name=data["name"],
            number=data["phone"],
            username=username,
            title=data["title"],
            description=data["description"]
        )
    if create_order is True:
        await message.answer("Спасибо, заказ улетел в студию. Ждите пока с вами свяжутся")
        await bot.send_message(ADMIN_ID, f"Новый заказ.\nТелефон: {data['phone']}\ntelegram: @{username}")
    else:
        await message.answer("Произошла ошибка с отправкой заказа. Попробуйте позже", reply_markup=main_menu())
    await state.clear()

async def main():
    await dp.start_polling(bot)

if __name__ == '__main__':
    logger.info("Бот удачно запущен")
    asyncio.run(main())