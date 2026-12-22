from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

def admin_menu() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="Открыть на сайте", url="http://127.0.0.1:8000/")
    builder.button(text="GitHub", url="https://github.com/daniilbik2013/fastapi-postgresql")
    builder.adjust(1)
    return builder.as_markup()

def main_menu() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="Зачем это ?", callback_data="what")
    builder.button(text="Создать заказ", callback_data="send")
    builder.button(text="GitHub", url="https://github.com/daniilbik2013/fastapi-postgresql")
    builder.adjust(1)
    return builder.as_markup()

def menu_back() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="На главную", callback_data="back")
    builder.adjust(1)
    return builder.as_markup()