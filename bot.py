import asyncio
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.context import FSMContext
from aiogram.filters.state import StateFilter

from config import API_TOKEN, CHANNEL_ID
from states import RegistrationState, FilterState
from database import create_db, insert_user, filter_users_start, filter_users_end

dp = Dispatcher(storage=MemoryStorage())
logging.basicConfig(level=logging.INFO)
bot = Bot(token=API_TOKEN)

create_db()


start_buttons = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📝 Ro‘yxatdan o‘tish")],
        [KeyboardButton(text="🔍 Filter")]
    ],
    resize_keyboard=True
)

@dp.message(CommandStart())
async def start_cmd(message: Message):
    await message.answer(
        f"Salom, {message.from_user.full_name}! 😊\nQuyidagilardan birini tanlang:",
        reply_markup=start_buttons
    )


### --- FILTER MENUSI --- ###

filter_buttons = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🔠 Ism boshidan"), KeyboardButton(text="🔚 Ism oxiridan")],
        [KeyboardButton(text="⬅️ Orqaga")]
    ],
    resize_keyboard=True
)

@dp.message(F.text == "🔍 Filter")
async def filter_menu(message: Message, state: FSMContext):
    await message.answer("Qaysi turdagi filterni tanlaysiz?", reply_markup=filter_buttons)
    await state.set_state(FilterState.tanlash)


@dp.message(StateFilter(FilterState.tanlash))
async def filter_tanlash(message: Message, state: FSMContext):
    if message.text == "🔠 Ism boshidan":
        await message.answer("Qaysi harfdan boshlansin? Harfni kiriting:")
        await state.update_data(mode="start")
        await state.set_state(FilterState.harf_kiritish)

    elif message.text == "🔚 Ism oxiridan":
        await message.answer("Qaysi harf bilan tugasin? Harfni kiriting:")
        await state.update_data(mode="end")
        await state.set_state(FilterState.harf_kiritish)

    elif message.text == "⬅️ Orqaga":
        await state.clear()
        await message.answer("Bosh sahifa!", reply_markup=start_buttons)
    else:
        await message.answer("Iltimos tugmalardan birini tanlang!")


@dp.message(StateFilter(FilterState.harf_kiritish))
async def filter_qidirish(message: Message, state: FSMContext):
    letter = message.text.strip()
    data = await state.get_data()
    mode = data.get("mode")

    if len(letter) != 1:
        return await message.answer("Faqat 1 ta harf kiriting!")

    if mode == "start":
        users = filter_users_start(letter)
    else:
        users = filter_users_end(letter)

    if not users:
        await message.answer("❌ Bunday userlar yo‘q!", reply_markup=start_buttons)
        return await state.clear()

    for u in users:
        user_text = (f"🆔 Chat ID: {u[1]}\n"
                     f"👤 Ism: {u[2]}\n"
                     f"👤 Familiya: {u[3]}\n"
                     f"🎂 Yosh: {u[4]}\n"
                     f"📞 Telefon: {u[5]}\n"
                     f"💻 Login: {u[6]}\n"
                     f"🔒 Parol: {u[7]}\n")
        await message.answer(user_text)

    await message.answer("Bosh menyuga qaytdingiz!", reply_markup=start_buttons)
    await state.clear()


### --- REGISTRATION --- ###

@dp.message(F.text == "📝 Ro‘yxatdan o‘tish")
async def reg_start(message: Message, state: FSMContext):
    await message.answer("Ismingizni kiriting:")
    await state.set_state(RegistrationState.ism)


@dp.message(StateFilter(RegistrationState.ism))
async def ism_handler(message: Message, state: FSMContext):
    await state.update_data(ism=message.text)
    await message.answer("Familiyangizni kiriting:")
    await state.set_state(RegistrationState.familiya)


@dp.message(StateFilter(RegistrationState.familiya))
async def familiya_handler(message: Message, state: FSMContext):
    await state.update_data(familiya=message.text)
    await message.answer("Yoshingizni kiriting:")
    await state.set_state(RegistrationState.yosh)


telefon_button = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="📞 Telefon raqam yuborish", request_contact=True)]],
    resize_keyboard=True
)

@dp.message(StateFilter(RegistrationState.yosh))
async def yosh_handler(message: Message, state: FSMContext):
    await state.update_data(yosh=message.text)
    await message.answer("Telefon raqamingizni yuboring:", reply_markup=telefon_button)
    await state.set_state(RegistrationState.telefon_raqam)


@dp.message(StateFilter(RegistrationState.telefon_raqam))
async def tel_handler(message: Message, state: FSMContext):
    await state.update_data(telefon_raqam=message.contact.phone_number)
    await message.answer("Login kiriting:", reply_markup=ReplyKeyboardRemove())
    await state.set_state(RegistrationState.login)



@dp.message(StateFilter(RegistrationState.login))
async def login_handler(message: Message, state: FSMContext):
    await state.update_data(login=message.text)
    await message.answer("Parol kiriting:")
    await state.set_state(RegistrationState.parol)


tasdiqlash_button = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="✅ Tasdiqlash")],
        [KeyboardButton(text="❌ Bekor qilish")]
    ], resize_keyboard=True
)

@dp.message(StateFilter(RegistrationState.parol))
async def parol_handler(message: Message, state: FSMContext):
    await state.update_data(parol=message.text)
    data = await state.get_data()

    text = (f"Ismingiz: {data['ism']}\n"
            f"Familiya: {data['familiya']}\n"
            f"Yosh: {data['yosh']}\n"
            f"Telefon: {data['telefon_raqam']}\n"
            f"Login: {data['login']}\n"
            f"Parol: {data['parol']}")

    await message.answer(text, reply_markup=tasdiqlash_button)
    await state.set_state(RegistrationState.tasdiqlash)


@dp.message(StateFilter(RegistrationState.tasdiqlash))
async def tasdiqlash_handler(message: Message, state: FSMContext):

    # Bekor qilish
    if message.text == "❌ Bekor qilish":
        await message.answer("Bekor qilindi.", reply_markup=start_buttons)
        return await state.clear()

    # Tasdiqlash bosilganda
    if message.text == "✅ Tasdiqlash":
        data = await state.get_data()

        insert_user(
            chat_id=message.from_user.id,
            ism=data["ism"],
            familiya=data["familiya"],
            yosh=int(data["yosh"]),
            telefon_raqam=data["telefon_raqam"],
            login=data["login"],
            parol=data["parol"]
        )

        await message.answer("Muvaffaqiyatli ro‘yxatdan o‘tdingiz!", reply_markup=start_buttons)
        await bot.send_message(CHANNEL_ID, f"Yangi user ro‘yxatdan o‘tdi:\n{data}")
        return await state.clear()

    # Noto‘g‘ri matn kiritsa
    await message.answer("Iltimos, tugmalardan foydalaning!")

async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
