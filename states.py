from aiogram.fsm.state import State, StatesGroup

class RegistrationState(StatesGroup):
    ism = State()
    familiya = State()
    yosh = State()
    telefon_raqam = State()
    login = State()
    parol = State()
    tasdiqlash = State()

class FilterState(StatesGroup):
    tanlash = State()
    harf_kiritish = State()
