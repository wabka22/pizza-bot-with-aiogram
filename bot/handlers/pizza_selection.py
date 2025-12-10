import asyncio
from aiogram import Router, F, Bot
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery
from bot.domain.fsm import Order
from bot.bot_core.keyboards import Keyboards

router = Router()


@router.callback_query(
    Order.wait_for_pizza_name,
    F.data.startswith("pizza_"),
)
async def pizza_selection_handler(
    callback: CallbackQuery,
    bot: Bot,
    state: FSMContext,
) -> None:
    pizza_name = callback.data.replace("pizza_", "").replace("_", " ").title()

    await asyncio.gather(
        state.update_data(pizza_name=pizza_name),
        state.set_state(Order.wait_for_pizza_size),
        bot.answer_callback_query(callback.id),
        bot.delete_message(
            chat_id=callback.message.chat.id,
            message_id=callback.message.message_id,
        ),
        bot.delete_message(
            chat_id=callback.message.chat.id,
            message_id=callback.message.message_id - 1,
        ),
        bot.send_message(
            chat_id=callback.message.chat.id,
            text="👨‍🍳 Выберите размер пиццы:",
            reply_markup=Keyboards.size_selection(),
        ),
    )
