import asyncio
from aiogram import Bot, Router, F
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext
from bot.domain.fsm import Order
from bot.bot_core.keyboards import Keyboards

router = Router()


@router.callback_query(
    Order.wait_for_drinks,
    F.data.startswith("drink_"),
)
async def pizza_drinks_handler(
    callback: CallbackQuery,
    bot: Bot,
    state: FSMContext,
) -> None:
    drink_mapping = {
        "drink_coca_cola": "Coca-Cola",
        "drink_pepsi": "Pepsi",
        "drink_orange_juice": "Апельсиновый сок",
        "drink_apple_juice": "Яблочный сок",
        "drink_water": "Вода",
        "drink_iced_tea": "Холодный чай",
        "drink_none": "Без напитка",
    }
    selected_drink = drink_mapping.get(callback.data, "Неизвестно")

    user_data = await state.get_data()
    pizza_name = user_data.get("pizza_name", "Неизвестно")
    pizza_size = user_data.get("pizza_size", "Неизвестно")

    order_summary = f"""🍕 **Ваш заказ:**

**Пицца:** {pizza_name}
**Размер:** {pizza_size}
**Напиток:** {selected_drink}

Всё верно?"""

    await asyncio.gather(
        state.update_data(drink=selected_drink),
        state.set_state(Order.wait_for_order_approve),
        bot.answer_callback_query(callback.id),
        bot.delete_message(
            chat_id=callback.message.chat.id, message_id=callback.message.message_id
        ),
        bot.send_message(
            chat_id=callback.message.chat.id,
            text=order_summary,
            parse_mode="Markdown",
            reply_markup=Keyboards.order_confirmation(),
        ),
    )
