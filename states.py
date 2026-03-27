from aiogram.fsm.state import State, StatesGroup


class Form(StatesGroup):
    started = State()
    played = State()
    choosed_gift = State()
    completed_step_1 = State()
    completed_step_2 = State()
    subscribed = State()