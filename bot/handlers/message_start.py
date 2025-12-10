import asyncio
from aiogram import Bot, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, ReplyKeyboardRemove

from bot.bot_core.keyboards import Keyboards
from bot.domain.fsm import Order

router = Router()


@router.message(Command("start"))
async def message_start(
    message: Message,
    bot: Bot,
    state: FSMContext,
) -> None:
    await state.clear()

    await state.set_state(Order.wait_for_pizza_name)

    await asyncio.gather(
        bot.send_message(
            chat_id=message.chat.id,
            text="🍕 ПРИВЕТСТВУЕМ В ЛУЧШЕЙ ПИЦЦЕРИИ! 🍕",
            reply_markup=ReplyKeyboardRemove(),
        ),
        bot.send_message(
            chat_id=message.chat.id,
            text="Пожалуйста, выберите тип пиццы:",
            reply_markup=Keyboards.pizza_selection(),
        ),
    )
