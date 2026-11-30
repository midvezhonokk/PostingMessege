import asyncio
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode, ChatAction, PollType, DiceEmoji
from aiogram.types import (
    Message, CallbackQuery, FSInputFile,
    InputMediaPhoto, InputMediaVideo,
    BotCommand, BotCommandScopeChat,
    ReactionTypeEmoji,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
from aiogram.utils.markdown import (
    hbold, hitalic, hcode, hlink,
    hunderline, hstrikethrough, hblockquote,
)
from aiogram.exceptions import TelegramRetryAfter, TelegramBadRequest

from config import settings

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

bot = Bot(
    token=settings.bot_token,
    default=DefaultBotProperties(
        parse_mode=ParseMode.HTML,
        link_preview_is_disabled=True,
    ),
)
dp = Dispatcher()


# ==========================================
# 1. КРАСИВЫЙ ТЕКСТ
# ==========================================

@dp.message(F.text == "/text_demo")
async def demo_text(message: Message):
    text = (
        f"{hbold('Жирный текст')}\n"
        f"{hitalic('Курсив')}\n"
        f"{hunderline('Подчёркнутый')}\n"
        f"{hstrikethrough('Зачёркнутый')}\n"
        f'<span class="tg-spoiler">Спойлер</span>\n'
        f"{hcode('моноширинный код')}\n"
        f"{hblockquote('Цитата — для важных мыслей.')}\n"
        f"{hlink('Ссылка на Telegram', 'https://t.me/telegram')}\n"
        f"<pre language='python'>print('Блок кода с подсветкой')</pre>\n"
        f"<u>Подчёркивание</u>, <s>зачёркивание</s>"
    )
    await message.answer(text)


# ==========================================
# 2. МЕДИА
# ==========================================

@dp.message(F.text == "/photo")
async def send_photo(message: Message):
    await message.answer_photo(
        photo="https://picsum.photos/800/600",
        caption=f"{hbold('Случайное фото')}\n{hitalic('Подпись с форматированием')}",
    )


@dp.message(F.text == "/video")
async def send_video(message: Message):
    await message.answer_video(
        video="https://sample-videos.com/video321/mp4/720/big_buck_bunny_720p_1mb.mp4",
        caption="<b>Видео</b> с подписью",
        width=1280, height=720, duration=10,
        supports_streaming=True,
    )


@dp.message(F.text == "/document")
async def send_document(message: Message):
    try:
        await message.answer_document(FSInputFile("test.txt"), caption="Документ")
    except FileNotFoundError:
        await message.answer_document(
            "https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf",
            caption="PDF документ",
        )


@dp.message(F.text == "/audio")
async def send_audio(message: Message):
    await message.answer_audio(
        audio="https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3",
        caption="Аудиотрек",
        performer="Исполнитель",
        title="Название трека",
    )


@dp.message(F.text == "/voice")
async def send_voice(message: Message):
    await message.answer_voice(
        voice="https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3"
    )


@dp.message(F.text == "/gif")
async def send_animation(message: Message):
    await message.answer_animation(
        animation="https://media.giphy.com/media/3o7TKSjRrfIPjeiVyM/giphy.gif",
        caption="Анимация (GIF)",
    )


# ==========================================
# 3. АЛЬБОМ
# ==========================================

@dp.message(F.text == "/album")
async def send_album(message: Message):
    media = [
        InputMediaPhoto(media="https://picsum.photos/id/1/800/600", caption="Первое фото"),
        InputMediaPhoto(media="https://picsum.photos/id/2/800/600", caption="Второе фото"),
        InputMediaVideo(
            media="https://sample-videos.com/video321/mp4/720/big_buck_bunny_720p_1mb.mp4",
            caption="Видео в альбоме",
        ),
    ]
    await message.answer_media_group(media=media)


# ==========================================
# 4. ОПРОСЫ
# ==========================================

@dp.message(F.text == "/poll")
async def send_poll(message: Message):
    await message.answer_poll(
        question="Какой язык программирования вы предпочитаете?",
        options=["Python", "JavaScript", "Rust", "Go", "Другой"],
        is_anonymous=False,
        allows_multiple_answers=True,
    )


@dp.message(F.text == "/quiz")
async def send_quiz(message: Message):
    await message.answer_poll(
        question="Столица Австралии?",
        options=["Сидней", "Мельбурн", "Канберра", "Брисбен"],
        type=PollType.QUIZ,
        correct_option_id=2,
        explanation="Канберра — столица Австралии, а не Сидней.",
        is_anonymous=False,
        open_period=60,
    )


# ==========================================
# 5. ГЕО / КОНТАКТЫ / DICE
# ==========================================

@dp.message(F.text == "/location")
async def send_location(message: Message):
    await message.answer_location(latitude=55.7558, longitude=37.6173)


@dp.message(F.text == "/contact")
async def send_contact(message: Message):
    await message.answer_contact(
        phone_number="+79991234567",
        first_name="Иван",
        last_name="Петров",
    )


@dp.message(F.text == "/dice")
async def send_dice(message: Message):
    await message.answer_dice(emoji=DiceEmoji.DICE)


# ==========================================
# 6. КЛАВИАТУРЫ
# ==========================================

@dp.message(F.text == "/inline_keyboard")
async def send_inline_keyboard(message: Message):
    builder = InlineKeyboardBuilder()
    builder.button(text="Нажми меня", callback_data="button_pressed")
    builder.button(text="Открыть сайт", url="https://example.com")
    builder.adjust(2)
    await message.answer("Выберите действие:", reply_markup=builder.as_markup())


@dp.callback_query(F.data == "button_pressed")
async def on_callback(callback: CallbackQuery):
    await callback.answer("Вы нажали кнопку!", show_alert=True)
    await callback.message.edit_text("Текст изменён после нажатия.")


@dp.message(F.text == "/reply_keyboard")
async def send_reply_keyboard(message: Message):
    builder = ReplyKeyboardBuilder()
    builder.button(text="📍 Локация", request_location=True)
    builder.button(text="📞 Контакт", request_contact=True)
    builder.button(text="🎲 Кубик")
    builder.adjust(2)
    await message.answer(
        "Это reply-клавиатура.",
        reply_markup=builder.as_markup(resize_keyboard=True),
    )


# ==========================================
# 7. РЕАКЦИИ
# ==========================================

@dp.message(F.text == "/react")
async def send_with_reaction(message: Message):
    sent = await message.answer("Это сообщение с реакцией 🔥")
    try:
        await bot.set_message_reaction(
            chat_id=sent.chat.id,
            message_id=sent.message_id,
            reaction=[ReactionTypeEmoji(emoji="🔥")],
        )
    except TelegramBadRequest:
        await message.answer("Не удалось поставить реакцию (нужны права).")


# ==========================================
# 8. СЛУЖЕБНЫЕ СТАТУСЫ
# ==========================================

@dp.message(F.text == "/typing")
async def typing_action(message: Message):
    await bot.send_chat_action(chat_id=message.chat.id, action=ChatAction.TYPING)
    await asyncio.sleep(2)
    await message.answer("Сообщение после статуса 'печатает'")


# ==========================================
# 9. ОТПРАВКА В КАНАЛ
# ==========================================

async def send_to_channel_demo():
    text = (
        f"{hbold('🌟 Добро пожаловать в наш канал!')}\n\n"
        f"{hitalic('Здесь мы публикуем только самое интересное.')}\n"
        f"{hblockquote('Не забывайте подписываться и ставить реакции!')}"
    )
    builder = InlineKeyboardBuilder()
    builder.button(text="📢 Подписаться", url="https://t.me/your_channel")
    builder.button(text="💬 Чат", url="https://t.me/your_chat")

    try:
        await bot.send_message(
            chat_id=settings.channel_id,
            text=text,
            reply_markup=builder.as_markup(),
        )
        log.info("Сообщение отправлено в канал")
    except TelegramRetryAfter as e:
        log.warning("Flood limit: ждём %s сек.", e.retry_after)
        await asyncio.sleep(e.retry_after)
    except Exception as e:
        log.error("Ошибка отправки в канал: %s", e)


# ==========================================
# 10. КОМАНДЫ БОТА
# ==========================================

async def set_commands():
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

    admin_commands = commands + [
        BotCommand(command="send_to_channel", description="📤 Отправить в канал"),
    ]
    try:
        await bot.set_my_commands(
            admin_commands,
            scope=BotCommandScopeChat(chat_id=settings.admin_id),
        )
    except TelegramBadRequest:
        log.warning("Не удалось установить команды для админа")


# ==========================================
# 11. АДМИН-КОМАНДА ОТПРАВКИ В КАНАЛ
# ==========================================

@dp.message(F.text == "/send_to_channel")
async def cmd_send_to_channel(message: Message):
    if message.from_user.id != settings.admin_id:
        await message.answer("⛔ Только для администратора.")
        return
    await send_to_channel_demo()
    await message.answer("✅ Отправлено в канал.")


# ==========================================
# 12. ЗАПУСК
# ==========================================

async def main():
    try:
        me = await bot.get_me()
        chat = await bot.get_chat(settings.channel_id)
        log.info("Бот @%s запущен", me.username)
        log.info("Канал: %s (id=%s)", chat.title, chat.id)
    except Exception as e:
        log.error("Не удалось проверить канал %s: %s", settings.channel_id, e)
        return

    await set_commands()
    log.info("Бот запущен. Отправьте /text_demo, /album, /quiz и другие команды.")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())


# ==========================================
# 13. БАЗОВЫЕ КОМАНДЫ И FALLBACK
# ==========================================

@dp.message(F.text == "/start")
async def cmd_start(message: Message):
    await message.answer(
        "<b>Привет!</b> Я умею отправлять в канал всё, что позволяет Bot API.\n\n"
        "Посмотрите список команд в меню слева от поля ввода — "
        "там есть форматирование, медиа, опросы, клавиатуры и другое."
    )


@dp.message(F.text == "/help")
async def cmd_help(message: Message):
    await message.answer(
        "Доступные команды:\n"
        "/text_demo — все виды форматирования\n"
        "/photo, /video, /album, /audio, /voice, /gif, /document — медиа\n"
        "/poll, /quiz — опросы\n"
        "/location, /contact, /dice — гео и кубик\n"
        "/inline_keyboard, /reply_keyboard — клавиатуры\n"
        "/react, /typing — реакции и статусы\n"
        "/send_to_channel — админская отправка в канал"
    )


@dp.message()
async def fallback(message: Message):
    """Ловит всё, что не подошло под другие обработчики."""
    await message.answer(
        "Не понял команду 🤔 Нажмите /help или выберите команду в меню."
    )
