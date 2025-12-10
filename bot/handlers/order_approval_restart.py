import asyncio
from aiogram import F, Bot, Router
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext
from bot.domain.fsm import Order
from bot.bot_core.keyboards import Keyboards

router = Router()


@router.callback_query(
    Order.wait_for_order_approve,
    F.data == "order_restart",
)
async def order_approval_restart_handler(
    callback: CallbackQuery,
    bot: Bot,
    state: FSMContext,
) -> None:
    await asyncio.gather(
        state.clear(),
        state.set_state(Order.wait_for_pizza_name),
        bot.answer_callback_query(callback.id),
        bot.delete_message(
            chat_id=callback.message.chat.id, message_id=callback.message.message_id
        ),
        bot.send_message(
            chat_id=callback.message.chat.id,
            text="🍕 Выберите пиццу:",
            reply_markup=Keyboards.pizza_selection(),
        ),
    )
