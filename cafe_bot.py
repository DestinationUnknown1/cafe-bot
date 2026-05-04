
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ContextTypes,
)


TOKEN = "8241736389:AAGOEMqMPcVMipn9GcvQKNXTN85FNBZNjIc"  

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


CAFE_DATA = {
    "drinks": {
        "title": "☕ Напитки",
        "items": [
            ("Американо", "120 ₽"),
            ("Капучино", "180 ₽"),
            ("Латте", "200 ₽"),
            ("Флэт уайт", "210 ₽"),
            ("Матча латте", "230 ₽"),
            ("Горячий шоколад", "190 ₽"),
            ("Свежевыжатый апельсиновый сок", "220 ₽"),
            ("Лимонад домашний", "150 ₽"),
        ],
    },
    "desserts": {
        "title": "🍰 Десерты",
        "items": [
            ("Чизкейк Нью-Йорк", "280 ₽"),
            ("Тирамису", "320 ₽"),
            ("Медовик", "260 ₽"),
            ("Шоколадный фондан", "350 ₽"),
            ("Панна-котта", "240 ₽"),
            ("Круассан с миндалём", "180 ₽"),
        ],
    },
    "mains": {
        "title": "🍽 Основные блюда",
        "items": [
            ("Яйца Бенедикт", "380 ₽"),
            ("Авокадо-тост с лососем", "420 ₽"),
            ("Боул с киноа и овощами", "360 ₽"),
            ("Клубный сэндвич", "340 ₽"),
            ("Паста карбонара", "430 ₽"),
            ("Брускетта с томатами", "290 ₽"),
        ],
    },
}



def main_menu_keyboard() -> InlineKeyboardMarkup:
    keyboard = [
        [InlineKeyboardButton("📋 Меню кафе", callback_data="menu")],
        [InlineKeyboardButton("📍 Адрес и часы работы", callback_data="address")],
        [InlineKeyboardButton("📞 Связаться с нами", callback_data="contact")],
        [InlineKeyboardButton("🎁 Акции и скидки", callback_data="promo")],
        [InlineKeyboardButton("⭐ Оставить отзыв", callback_data="review")],
        [InlineKeyboardButton("ℹ️ О нас", callback_data="about")],
    ]
    return InlineKeyboardMarkup(keyboard)


def menu_keyboard() -> InlineKeyboardMarkup:
    keyboard = [
        [InlineKeyboardButton("☕ Напитки", callback_data="drinks")],
        [InlineKeyboardButton("🍰 Десерты", callback_data="desserts")],
        [InlineKeyboardButton("🍽 Основные блюда", callback_data="mains")],
        [InlineKeyboardButton("🔙 Назад в главное меню", callback_data="back_main")],
    ]
    return InlineKeyboardMarkup(keyboard)


def back_keyboard(back_to: str = "back_main") -> InlineKeyboardMarkup:
    """Кнопка «Назад» — возвращает в меню раздела или в главное."""
    label = "🔙 Назад к разделу меню" if back_to == "back_menu" else "🔙 Назад в главное меню"
    return InlineKeyboardMarkup([[InlineKeyboardButton(label, callback_data=back_to)]])




WELCOME_TEXT = (
    "☕ *Добро пожаловать в кафе «Уютный Уголок»!*\n\n"
    "Мы рады видеть вас в нашем уютном местечке, где каждый гость — особенный.\n\n"
    "Выберите, что вас интересует:"
)

ABOUT_TEXT = (
    "ℹ️ *О нас*\n\n"
    "Кафе «Уютный Уголок» — это место, где вкусная еда встречается с тёплой атмосферой.\n\n"
    "📅 Открыты с 2019 года\n"
    "👨‍🍳 Наши повара — выпускники ведущих кулинарных школ\n"
    "🌿 Используем только свежие и местные продукты\n"
    "♻️ Экологичная упаковка для take-away\n\n"
    "Наша миссия — подарить вам отличное настроение через вкусную еду и душевный сервис."
)

ADDRESS_TEXT = (
    "📍 *Адрес и часы работы*\n\n"
    "🗺 ул. Центральная, 42, г. Москва\n"
    "🚇 м. Чистые Пруды, 5 минут пешком\n\n"
    "⏰ *Часы работы:*\n"
    "Пн–Пт: 08:00 – 22:00\n"
    "Сб–Вс: 09:00 – 23:00\n\n"
    "🚗 Парковка бесплатная для гостей кафе (за зданием)"
)

CONTACT_TEXT = (
    "📞 *Связаться с нами*\n\n"
    "📱 Телефон: +7 (495) 123-45-67\n"
    "📧 Email: hello@uutny-ugolok.ru\n"
    "📸 Instagram: @uutny_ugolok\n"
    "💬 ВКонтакте: vk.com/uutny_ugolok\n\n"
    "Мы ответим на ваш вопрос в течение 30 минут в рабочее время!\n\n"
    "Также вы можете написать напрямую в этот чат — мы обязательно ответим. ✉️"
)

PROMO_TEXT = (
    "🎁 *Акции и скидки*\n\n"
    "🌅 *Завтрак выгоднее!*\n"
    "Скидка 15% на всё меню с 08:00 до 11:00 ежедневно\n\n"
    "☕ *Счастливый час*\n"
    "Купи 2 напитка — третий в подарок! Действует пн–пт с 14:00 до 16:00\n\n"
    "🎂 *День рождения*\n"
    "В день рождения десерт за наш счёт. Просто покажи документ!\n\n"
    "💳 *Карта лояльности*\n"
    "Каждый 10-й кофе — бесплатно. Спросите у кассира."
)

REVIEW_TEXT = (
    "⭐ *Оставить отзыв*\n\n"
    "Нам очень важно ваше мнение! Расскажите о своём впечатлении:\n\n"
    "📝 Напишите ваш отзыв прямо в этот чат — мы его обязательно прочитаем.\n\n"
    "Или оставьте отзыв на наших платформах:\n"
    "🔸 2GIS: 2gis.ru/moscow/firm/uutny-ugolok\n"
    "🔸 Яндекс.Карты: yandex.ru/maps/org/uutny_ugolok\n"
    "🔸 Google Maps: maps.google.com/?q=Уютный+Уголок+Москва"
)


def format_menu_section(section_key: str) -> str:
    """Форматирует позиции меню в читаемый текст."""
    data = CAFE_DATA[section_key]
    lines = [f"*{data['title']}*\n"]
    for name, price in data["items"]:
        lines.append(f"• {name} — {price}")
    lines.append("\n_Для заказа обратитесь к официанту или позвоните нам._")
    return "\n".join(lines)




async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /start и ключевых слов."""
    await update.message.reply_text(
        WELCOME_TEXT,
        parse_mode="Markdown",
        reply_markup=main_menu_keyboard(),
    )


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработка текстовых сообщений — ключевые слова-триггеры."""
    text = update.message.text.lower().strip()

    triggers = {
        ("привет", "здравствуй", "добрый", "hi", "hello", "начать", "старт", "меню", "start"): "start",
        ("адрес", "где", "находится", "местонахождение", "проехать"): "address",
        ("телефон", "контакт", "связь", "написать", "позвонить"): "contact",
        ("акция", "скидка", "акции", "скидки", "бонус", "карта лояльности"): "promo",
        ("отзыв", "оценка", "понравилось", "понравился"): "review",
        ("о нас", "о кафе", "кто вы", "расскажите о себе"): "about",
        ("кофе", "чай", "напиток", "напитки", "лatte", "капучино", "американо"): "drinks",
        ("торт", "пирожное", "десерт", "десерты", "сладкое", "чизкейк", "тирамису"): "desserts",
        ("еда", "блюда", "обед", "паста", "сэндвич", "перекус"): "mains",
    }

    intent = None
    for keys, action in triggers.items():
        if any(kw in text for kw in keys):
            intent = action
            break

    if intent == "start":
        await update.message.reply_text(WELCOME_TEXT, parse_mode="Markdown", reply_markup=main_menu_keyboard())
    elif intent == "address":
        await update.message.reply_text(ADDRESS_TEXT, parse_mode="Markdown", reply_markup=back_keyboard())
    elif intent == "contact":
        await update.message.reply_text(CONTACT_TEXT, parse_mode="Markdown", reply_markup=back_keyboard())
    elif intent == "promo":
        await update.message.reply_text(PROMO_TEXT, parse_mode="Markdown", reply_markup=back_keyboard())
    elif intent == "review":
        await update.message.reply_text(REVIEW_TEXT, parse_mode="Markdown", reply_markup=back_keyboard())
    elif intent == "about":
        await update.message.reply_text(ABOUT_TEXT, parse_mode="Markdown", reply_markup=back_keyboard())
    elif intent in ("drinks", "desserts", "mains"):
        await update.message.reply_text(
            format_menu_section(intent),
            parse_mode="Markdown",
            reply_markup=back_keyboard("back_menu"),
        )
    else:
       
        await update.message.reply_text(
            "Я не совсем понял ваш запрос 😊\n"
            "Пожалуйста, воспользуйтесь меню ниже или напишите нам напрямую: +7 (495) 123-45-67",
            reply_markup=main_menu_keyboard(),
        )




CALLBACK_MAP = {
    "about":   (ABOUT_TEXT,   None),
    "address": (ADDRESS_TEXT, None),
    "contact": (CONTACT_TEXT, None),
    "promo":   (PROMO_TEXT,   None),
    "review":  (REVIEW_TEXT,  None),
}


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Единый обработчик всех inline-кнопок."""
    query = update.callback_query
    await query.answer()  
    data = query.data

    if data == "back_main":
        await query.edit_message_text(WELCOME_TEXT, parse_mode="Markdown", reply_markup=main_menu_keyboard())

    elif data == "back_menu":
        await query.edit_message_text(
            "📋 *Меню кафе «Уютный Уголок»*\n\nВыберите раздел:",
            parse_mode="Markdown",
            reply_markup=menu_keyboard(),
        )

    elif data == "menu":
        await query.edit_message_text(
            "📋 *Меню кафе «Уютный Уголок»*\n\nВыберите раздел:",
            parse_mode="Markdown",
            reply_markup=menu_keyboard(),
        )

    elif data in ("drinks", "desserts", "mains"):
        await query.edit_message_text(
            format_menu_section(data),
            parse_mode="Markdown",
            reply_markup=back_keyboard("back_menu"),
        )

    elif data in CALLBACK_MAP:
        text, _ = CALLBACK_MAP[data]
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=back_keyboard())



