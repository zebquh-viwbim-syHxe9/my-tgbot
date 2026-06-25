import asyncio
from http.client import responses

from database import sql_table_create, sql_table_drop, sql_table_insert, sql_table_delete, sql_table_select_one
from telebot.async_telebot import AsyncTeleBot

from telebot.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

BOT_TOKEN = '8915180313:AAFHfojiuW9m-Gbzy0Bku8TqGAgLyn3nN2Q'
bot = AsyncTeleBot(BOT_TOKEN)

@bot.message_handler(commands=['start'])
async def send_welcome(message):
    user_name = f"{message.from_user.first_name} {message.from_user.last_name or ''}".strip()
    welcome_text = f"Салам, {user_name}! Это база данных твоих кентов. Здесь хранятся их скиллы, характеристики и ранги."

    markup = ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)

    btn_knet = KeyboardButton('📋 Список кентов')
    btn_help = KeyboardButton('❓ Справка')

    markup.add(btn_knet, btn_help)

    await bot.send_message(message.chat.id, welcome_text, reply_markup=markup)


@bot.message_handler(commands=['help'])
@bot.message_handler(func=lambda message: message.text == '❓ Справка')
async def send_help(message):
    help_text = (
        "<b>Команды для работы:</b>\n\n"
        "➕ <b>Добавление кента:</b>\n"
        "Отправьте текст строго в формате:\n"
        "<code>Добавить: Имя | Сильные стороны | Статус в банде</code>\n\n"
        "<b>Пример:</b>\n"
        "<code>Добавить: Санёк | Вывозит любой базар, починит жигу | Суетолог</code>\n\n"
        "🔄 <b>Обновление данных:</b>\n"
        "Отправьте текст строго в формате:\n"
        "<code>Обновить: ID | Новое Имя | Сильные стороны | Статус в банде</code>\n\n               "
        "<b>Пример:</b>\n"
        "<code>Обновить: 1 | Асад | Шкаф который думает что он Chad | Тру Адамс</code>\n\n"
        "❌ <b>Удаление:</b>\n"
        "<code>/delete ID</code> или <code>Удалить: ID</code>\n\n"
        "📋 <b>Просмотр списка:</b> /kents или кнопка ниже"
    )

    inline_markup = InlineKeyboardMarkup()

    btn_show = InlineKeyboardButton("📋 Показать список кентов", callback_data="show_kents")
    inline_markup.add(btn_show)

    await bot.send_message(message.chat.id, help_text, parse_mode="HTML", reply_markup=inline_markup)


@bot.message_handler(commands=['kents'])
@bot.message_handler(func=lambda message: message.text == '📋 Список кентов')
async def process_kents_command(message):
    loading_msg = await bot.send_message(message.chat.id, "⌛ <i>Загружаю список кентов из базы...</i>",
                                         parse_mode="HTML")

    try:
        kents_data = sql_table_insert()

        if not kents_data:
            await bot.send_message("📋 <b>В базе данных пока нет кентов.</b>", message.chat.id,
                                        loading_msg.message_id, parse_mode="HTML")
            return

        response_text = "🎓 <b>СПИСОК КЕНТОВ</b> 🎓\n"
        response_text += f"Всего в базе: <b>{len(kents_data)}</b> пацанов(а)\n"
        response_text += "────────────────────────\n\n"

        for kent in kents_data:
            ke_id = kent[0]
            ke_name = kent[1]
            ke_skill = kent[2]
            ke_status = kent[2]

            response_text = f"🆔 <b>ID:</b> <code>{ke_id}</code>\n"
            response_text += f"👤 <b>Имя:</b> {ke_name}\n"
            response_text += f"🔥 <b>Скиллы:</b> {ke_skill}\n"
            response_text += f"📊 <b>Стату:</b> {ke_status}\n"
            response_text += "────────────────────────\n"

        await bot.send_message(message.chat.id, response_text, parse_mode="HTML")

    except Exception as e:
            print(f"Ошибка при генерации красивого списка: {e}")
            await bot.edit_message_text(f"❌ Произошла ошибка при обработке списка кентов.", message.chat.id,
                                        loading_msg.message_id)

@bot.message_handler(func=lambda message: message.text and message.text.strip().startswith("Добавить:"))
async def process_kents_command(message):
    try:
        raw_data = message.text.replace("Добавить:", "").strip()
        parts =[part.strip() for part in raw_data.split(",")]


        if len(parts) != 3:
            await bot.replay_to(
                message.chat.id,
                "❌ Ошибка! Вы должны передать ровно 5 параметров через разделитель '|'.\n"
                "Пример: <code>Добавить: Иван | 14.5 | Data Scientist | Middle | 15-06-2026</code>",
                parse_mode="HTML"
            )
            return

        name, skills, status = parts

        await asyncio.to_thread(sql_table_insert, name, skills, status)

        await bot.reply_to(
        message,
        f"✅ Успешно добавлено в базу!\n"
        f"👤 Кент: <b>{name}</b>\n"
        f"🏅 Статус: <code>{status}</code>\n"
        f"🔥 Скиллы: {skills}",
        parse_mode="HTML"
    )

    except Exception as e:
        print(f"Ошибка при вставке данных: {e}")
        await bot.reply_to(
            message,
            f"❌ Произошла непредвиденная ошибка: {e}",
            parse_mode="HTML"
        )

@bot.message_handler(commands=['delete'])
async def process_delete_command(message):
    parts = message.text.split()
    if len(parts) < 2:
        await bot.reply_to(message, f"Ошибка! Укажите ID кента.\nПример: <code>/delete 1</code>", parse_mode="HTML")
        return

    kent_id = parts[1]
    if not kent_id.isdigit():
        await bot.reply_to(message, f"❌  Ошибка! ID должен быть числом.", parse_mode="HTML")
        return

    try:
        success = await asyncio.to_thread(sql_table_delete, int(kent_id))

        if success:
            await bot.reply_to(message, f"✅ Кент с ID <b>{kent_id}</b> успешно удален из базы.",
                               parse_mode="HTML")
        else:
            await bot.reply_to(message, f"❌ Кент с ID <b>{kent_id}</b> не найден в базе данных.",
                               parse_mode="HTML")

    except Exception as e:
        print(f"Ошибка при удалении: {e}")
        await bot.reply_to(message, f"❌ Произошла ошибка при попытке удаления.", parse_mode="HTML")


@bot.message_handler(func=lambda message: message.text and message.text.strip().startswith("Удалить:"))
async def process_raw_delete(message):
    try:
        kent_id = message.text.replace("Удалить:", "").strip()

        if not kent_id.isdigit():
            await bot.reply_to(
                message,
                f"❌  Ошибка! ID должен быть целым числом.\nПример: <code>Удалить: 5</code>",
                parse_mode="HTML"
            )
            return

        success = await asyncio.to_thread(sql_table_delete, int(kent_id))

        if success:
            await bot.reply_to(message, f"✅ Кент с ID <b>{kent_id}</b> успешно удален.", parse_mode="HTML")
        else:
            await bot.reply_to(message, f"❌ Кент с ID <b>{kent_id}</b> не найден.", parse_mode="HTML")

    except Exception as e:
        await bot.reply_to(message, f"❌ Произошла непредвиденная ошибка: {e}", parse_mode="HTML")


@bot.callback_query_handler(func=lambda call: call.data.startswith("info_"))
async def callback_show_kent_details(call):
    kent_id = int(call.data.replace("info_", ""))

    # Получаем инфо из базы
    kent = await asyncio.to_thread(sql_table_select_one, kent_id)
    await bot.answer_callback_query(call.id)

    if not kent:
        await bot.send_message(call.message.chat.id, "❌ Кент не найден в базе данных!")
        return

    _, name, skills, status = kent

    response_text = (
        f"🆔 <b>ID кента:</b> <code>{kent_id}</code>\n"
        f"😎 <b>Имя/Погоняло:</b> {name}\n"
        f"🏅 <b>Ранг в банде:</b> {status}\n"
        f"────────────────────────\n"
        f"🔥 <b>Сильные стороны:</b>\n<i>{skills}</i>\n"
        f"────────────────────────\n"
    )
    await bot.send_message(call.message.chat.id, response_text, parse_mode="HTML")


@bot.callback_query_handler(func=lambda call: call.data == "show_kents")
async def callback_show_kents(call):
    await bot.answer_callback_query(call.id)
    await process_kents_command(call.message)



if __name__ == '__main__':
    print("Бот успешно запущен...")
    asyncio.run(bot.polling(non_stop=True))