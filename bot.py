import asyncio
import logging
from datetime import datetime
from aiogram import Bot, Dispatcher, F, types
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode, ChatAction, PollType, DiceEmoji
from aiogram.types import (
    Message, CallbackQuery, FSInputFile,
    InputMediaPhoto, InputMediaVideo, InputMediaDocument,
    InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardMarkup, KeyboardButton,
    BotCommand, BotCommandScopeChat,
    LabeledPrice, PreCheckoutQuery,
    ReactionTypeEmoji
)
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
from aiogram.utils.markdown import hbold, hitalic, hcode, hlink, hspoiler, hunderline, hstrikethrough, hblockquote
from aiogram.exceptions import TelegramRetryAfter, TelegramBadRequest

# --- КОНФИГУРАЦИЯ ---
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"
CHANNEL_ID = "@your_channel_username"  # или -1001234567890
ADMIN_ID = 123456789  # ваш Telegram ID для управления ботом

logging.basicConfig(level=logging.INFO)

# DefaultBotProperties позволяет задать parse_mode и link_preview по умолчанию для всех сообщений
bot = Bot(
    token=BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML, link_preview_is_disabled=True)
)
dp = Dispatcher()


# ==========================================
# 1. КРАСИВЫЙ ТЕКСТ И ФОРМАТИРОВАНИЕ
# ==========================================
# aiogram предоставляет удобные функции-хелперы (hbold, hitalic и т.д.),
# которые автоматически экранируют спецсимволы. Это безопаснее, чем писать HTML вручную.

@dp.message(F.text == "/text_demo")
async def demo_text(message: Message):
    """Демонстрация всех видов форматирования текста, доступных в Bot API."""
    text = (
        f"{hbold('Жирный текст')}\n"
        f"{hitalic('Курсив')}\n"
        f"{hunderline('Подчёркнутый')}\n"
        f"{hstrikethrough('Зачёркнутый')}\n"
        f"{hspoiler('Спойлер (скрытый текст)')}\n"
        f"{hcode('моноширинный код')}\n"
        f"{hblockquote('Цитата — отлично подходит для важных мыслей.')}\n"
        f"{hlink('Ссылка на Telegram', 'https://t.me/telegram')}\n"
        f"<pre language='python'>print('Блок кода с подсветкой синтаксиса')</pre>\n"
        f"<tg-emoji emoji-id='5368324170671202286'>🔥</tg-emoji> Кастомный эмодзи (премиум)\n"
        f"<u>Подчёркивание через HTML-тег</u>\n"
        f"<s>Зачёркивание через HTML-тег</s>\n"
        f"<span class='tg-spoiler'>Ещё один вариант спойлера</span>"
    )
    await message.answer(text)


# ==========================================
# 2. МЕДИА: ФОТО, ВИДЕО, ДОКУМЕНТЫ, АУДИО, СТИКЕРЫ, GIF
# ==========================================

@dp.message(F.text == "/photo")
async def send_photo(message: Message):
    """Отправка фото с подписью (caption тоже поддерживает форматирование)."""
    # Можно отправлять по URL, file_id или загружать файл
    photo_url = "https://picsum.photos/800/600"
    caption = f"{hbold('Случайное фото')}\n{hitalic('Подпись с форматированием')}"
    
    await message.answer_photo(
        photo=photo_url,
        caption=caption,
        # has_spoiler=True,  # Эффект спойлера на фото
        # protect_content=True,  # Запрет на пересылку и сохранение
    )


@dp.message(F.text == "/video")
async def send_video(message: Message):
    """Отправка видео с обложкой (thumbnail) и подписью."""
    video_url = "https://sample-videos.com/video321/mp4/720/big_buck_bunny_720p_1mb.mp4"
    await message.answer_video(
        video=video_url,
        caption="<b>Видео</b> с подписью",
        width=1280,
        height=720,
        duration=10,
        supports_streaming=True
    )


@dp.message(F.text == "/document")
async def send_document(message: Message):
    """Отправка файла-документа."""
    # Пример с локальным файлом (создайте файл test.txt рядом с ботом)
    try:
        doc = FSInputFile("test.txt")
        await message.answer_document(document=doc, caption="Документ")
    except FileNotFoundError:
        # Fallback: отправка по URL
        await message.answer_document(document="https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf", caption="PDF документ")


@dp.message(F.text == "/audio")
async def send_audio(message: Message):
    """Отправка аудио с исполнителем и названием."""
    await message.answer_audio(
        audio="https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3",
        caption="Аудиотрек",
        performer="Исполнитель",
        title="Название трека"
    )


@dp.message(F.text == "/voice")
async def send_voice(message: Message):
    """Голосовое сообщение."""
    await message.answer_voice(voice="https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3")


@dp.message(F.text == "/sticker")
async def send_sticker(message: Message):
    """Стикер. Нужен file_id существующего стикера или URL .webp."""
    # Вставьте сюда file_id любого стикера, который бот уже видел
    STICKER_FILE_ID = "CAACAgIAAxkBAAE..."
    try:
        await message.answer_sticker(sticker=STICKER_FILE_ID)
    except Exception:
        await message.answer("Стикер не найден. Отправьте боту любой стикер, и он запишет его file_id.")


@dp.message(F.text == "/gif")
async def send_animation(message: Message):
    """GIF-анимация."""
    await message.answer_animation(
        animation="https://media.giphy.com/media/3o7TKSjRrfIPjeiVyM/giphy.gif",
        caption="Анимация (GIF)"
    )


# ==========================================
# 3. АЛЬБОМЫ (МЕДИАГРУППЫ)
# ==========================================

@dp.message(F.text == "/album")
async def send_album(message: Message):
    """Альбом из 2–10 фото/видео/документов."""
    media = [
        InputMediaPhoto(media="https://picsum.photos/id/1/800/600", caption="Первое фото"),
        InputMediaPhoto(media="https://picsum.photos/id/2/800/600", caption="Второе фото"),
        InputMediaVideo(media="https://sample-videos.com/video321/mp4/720/big_buck_bunny_720p_1mb.mp4", caption="Видео в альбоме"),
    ]
    await message.answer_media_group(media=media)


# ==========================================
# 4. ОПРОСЫ И ВИКТОРИНЫ
# ==========================================

@dp.message(F.text == "/poll")
async def send_poll(message: Message):
    """Обычный опрос с несколькими вариантами."""
    await message.answer_poll(
        question="Какой язык программирования вы предпочитаете?",
        options=["Python", "JavaScript", "Rust", "Go", "Другой"],
        is_anonymous=False,
        allows_multiple_answers=True,
        # correct_option_id=None  # Для обычного опроса не нужен
    )


@dp.message(F.text == "/quiz")
async def send_quiz(message: Message):
    """Викторина с правильным ответом и пояснением."""
    await message.answer_poll(
        question="Столица Австралии?",
        options=["Сидней", "Мельбурн", "Канберра", "Брисбен"],
        type=PollType.QUIZ,
        correct_option_id=2,  # Индекс правильного ответа (Канберра)
        explanation="Канберра — столица Австралии, а не Сидней.",
        is_anonymous=False,
        open_period=60  # Автоматически закроется через 60 секунд
    )


# ==========================================
# 5. ГЕОЛОКАЦИИ, КОНТАКТЫ, DICE, ОПРОСЫ МЕСТОПОЛОЖЕНИЯ
# ==========================================

@dp.message(F.text == "/location")
async def send_location(message: Message):
    """Статичная геолокация."""
    await message.answer_location(latitude=55.7558, longitude=37.6173)  # Москва


@dp.message(F.text == "/live_location")
async def send_live_location(message: Message):
    """Live-геолокация (обновляется в реальном времени, до 8 часов)."""
    await message.answer_venue(
        latitude=55.7558, longitude=37.6173,
        title="Красная площадь", address="Москва, Красная площадь",
        # live_period=3600  # Включите для live-режима (секунды)
    )


@dp.message(F.text == "/contact")
async def send_contact(message: Message):
    """Контакт."""
    await message.answer_contact(
        phone_number="+79991234567",
        first_name="Иван",
        last_name="Петров",
        vcard="BEGIN:VCARD\nVERSION:3.0\nFN:Иван Петров\nTEL:+79991234567\nEND:VCARD"
    )


@dp.message(F.text == "/dice")
async def send_dice(message: Message):
    """Анимированный кубик (или другой эмодзи-кубик)."""
    await message.answer_dice(emoji=DiceEmoji.DICE)  # Или SLOT_MACHINE, BASKETBALL, FOOTBALL, BOWLING, DART


# ==========================================
# 6. КЛАВИАТУРЫ: INLINE И REPLY
# ==========================================

@dp.message(F.text == "/inline_keyboard")
async def send_inline_keyboard(message: Message):
    """Inline-клавиатура с колбэками, ссылками и WebApp."""
    builder = InlineKeyboardBuilder()
    builder.button(text="Нажми меня", callback_data="button_pressed")
    builder.button(text="Открыть сайт", url="https://example.com")
    builder.button(text="Поделиться", url="https://t.me/share/url?url=https://example.com")
    # builder.button(text="WebApp", web_app=types.WebAppInfo(url="https://example.com/app"))
    builder.adjust(2)  # По 2 кнопки в ряд
    
    await message.answer("Выберите действие:", reply_markup=builder.as_markup())


@dp.callback_query(F.data == "button_pressed")
async def on_callback(callback: CallbackQuery):
    """Обработчик нажатия на inline-кнопку."""
    await callback.answer("Вы нажали кнопку!", show_alert=True)
    await callback.message.edit_text("Текст изменён после нажатия.")


@dp.message(F.text == "/reply_keyboard")
async def send_reply_keyboard(message: Message):
    """Reply-клавиатура (заменяет системную клавиатуру)."""
    builder = ReplyKeyboardBuilder()
    builder.button(text="📍 Отправить локацию", request_location=True)
    builder.button(text="📞 Отправить контакт", request_contact=True)
    builder.button(text="🎲 Бросить кубик")
    builder.button(text="❌ Закрыть", callback_data="close_menu")  # Не сработает в reply, но для примера
    builder.adjust(2)
    
    await message.answer(
        "Это reply-клавиатура. Некоторые кнопки запрашивают данные.",
        reply_markup=builder.as_markup(resize_keyboard=True, one_time_keyboard=False)
    )


# ==========================================
# 7. РЕАКЦИИ
# ==========================================

@dp.message(F.text == "/react")
async def send_with_reaction(message: Message):
    """Отправка сообщения с реакцией (требует прав администратора в канале)."""
    sent = await message.answer("Это сообщение с реакцией 🔥")
    try:
        await bot.set_message_reaction(
            chat_id=sent.chat.id,
            message_id=sent.message_id,
            reaction=[ReactionTypeEmoji(emoji="🔥")]
        )
    except TelegramBadRequest:
        await message.answer("Не удалось поставить реакцию (возможно, нет прав).")


# ==========================================
# 8. ПЛАТЕЖИ (INVOICE) — демонстрация
# ==========================================

@dp.message(F.text == "/invoice")
async def send_invoice(message: Message):
    """Отправка счёта (требует подключения платёжного провайдера в BotFather)."""
    await message.answer_invoice(
        title="Подписка на премиум",
        description="Доступ к эксклюзивному контенту на 1 месяц",
        payload="premium_1_month",
        provider_token="YOUR_PROVIDER_TOKEN",  # Получите у BotFather
        currency="USD",
        prices=[LabeledPrice(label="Премиум", amount=999)]  # 9.99 USD (в центах)
    )


@dp.pre_checkout_query()
async def process_pre_checkout(query: PreCheckoutQuery):
    """Подтверждение перед оплатой."""
    await query.answer(ok=True)


# ==========================================
# 9. СЛУЖЕБНЫЕ СООБЩЕНИЯ И СТАТУСЫ
# ==========================================

@dp.message(F.text == "/typing")
async def typing_action(message: Message):
    """Показать статус 'печатает...' перед отправкой."""
    await message.bot.send_chat_action(chat_id=message.chat.id, action=ChatAction.TYPING)
    await asyncio.sleep(2)
    await message.answer("Сообщение после статуса 'печатает'")


@dp.message(F.text == "/dice_action")
async def dice_action(message: Message):
    """Статус 'отправляет кубик'."""
    await message.bot.send_chat_action(chat_id=message.chat.id, action=ChatAction.CHOOSE_STICKER)


# ==========================================
# 10. ОТПРАВКА В КАНАЛ (ОСНОВНАЯ ЦЕЛЬ)
# ==========================================

async def send_to_channel_demo():
    """Пример комплексной отправки в канал. Вызывайте по команде или по расписанию."""
    # Красивое приветственное сообщение
    text = (
        f"{hbold('🌟 Добро пожаловать в наш канал!')}\n\n"
        f"{hitalic('Здесь мы публикуем только самое интересное.')}\n"
        f"{hblockquote('Не забывайте подписываться и ставить реакции!')}"
    )
    
    # Inline-кнопки под сообщением в канале
    builder = InlineKeyboardBuilder()
    builder.button(text="📢 Подписаться", url="https://t.me/your_channel")
    builder.button(text="💬 Чат", url="https://t.me/your_chat")
    
    try:
        await bot.send_message(
            chat_id=CHANNEL_ID,
            text=text,
            reply_markup=builder.as_markup(),
            # disable_notification=True,  # Без звука
            # protect_content=True,  # Запрет пересылки
        )
        print("Сообщение отправлено в канал.")
    except TelegramRetryAfter as e:
        print(f"Flood limit! Ждём {e.retry_after} секунд.")
        await asyncio.sleep(e.retry_after)
    except Exception as e:
        print(f"Ошибка отправки в канал: {e}")


# ==========================================
# 11. НАСТРОЙКА КОМАНД БОТА (МЕНЮ)
# ==========================================

async def set_commands():
    """Устанавливает список команд в меню бота."""
    commands = [
        BotCommand(command="text_demo", description="🎨 Форматирование"),
        BotCommand(command="photo", description="🖼 Фото"),
        BotCommand(command="video", description="🎬 Видео"),
        BotCommand(command="album", description="📸 Альбом"),
        BotCommand(command="poll", description="📊 Опрос"),
        BotCommand(command="quiz", description="🧠 Викторина"),
        BotCommand(command="location", description="📍 Геолокация"),
        BotCommand(command="dice", description="🎲 Кубик"),
        BotCommand(command="inline_keyboard", description="⌨️ Inline-кнопки"),
        BotCommand(command="reply_keyboard", description="⌨️ Reply-кнопки"),
    ]
    await bot.set_my_commands(commands)
    # Можно установить разные команды для админа
    # await bot.set_my_commands(commands, scope=BotCommandScopeChat(chat_id=ADMIN_ID))


# ==========================================
# 12. ЗАПУСК
# ==========================================

async def main():
    await set_commands()
    print("Бот запущен. Отправьте /text_demo, /album, /quiz и другие команды.")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
