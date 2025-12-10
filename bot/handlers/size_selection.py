import asyncio
from aiogram import Bot, Router, F
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext
from bot.domain.fsm import Order
from bot.bot_core.keyboards import Keyboards

router = Router()


@router.callback_query(
    Order.wait_for_pizza_size,
    F.data.startswith("size_"),
)
async def pizza_size_handler(
    callback: CallbackQuery,
    bot: Bot,
    state: FSMContext,
) -> None:
    size_mapping = {
        "size_small": "Маленькая (25cm)",
        "size_medium": "Средняя (30cm)",
        "size_large": "Большая (35cm)",
        "size_xl": "Огромная (40cm)",
    }
    pizza_size = size_mapping.get(callback.data)

    await asyncio.gather(
        bot.answer_callback_query(callback.id),
        state.update_data(pizza_size=pizza_size),
        state.set_state(Order.wait_for_drinks),
        bot.delete_message(
            chat_id=callback.message.chat.id, message_id=callback.message.message_id
        ),
        bot.send_message(
            chat_id=callback.message.chat.id,
            text="🍻 Выберите напиток к пицце:",
            reply_markup=Keyboards.drinks_selection(),
        ),
    )
