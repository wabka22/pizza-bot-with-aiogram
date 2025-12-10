import asyncio
import json
import os
from aiogram import Bot, Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, LabeledPrice
from dotenv import load_dotenv
from bot.domain.fsm import Order

load_dotenv()

router = Router()


@router.callback_query(
    Order.wait_for_order_approve,
    F.data == "order_approve",
)
async def order_approval_approved_handler(
    callback: CallbackQuery,
    bot: Bot,
    state: FSMContext,
) -> None:
    user_data = await state.get_data()

    pizza_name = user_data.get("pizza_name", "Неизвестно")
    pizza_size = user_data.get("pizza_size", "Неизвестно")
    drink = user_data.get("drink", "Неизвестно")

    pizza_prices = {
        "Маленькая (25cm)": 35000,
        "Средняя (30cm)": 55000,
        "Большая (35cm)": 65000,
        "Огромная (40cm)": 75000,
    }

    drink_price = 10000
    pizza_price = pizza_prices.get(pizza_size, 60000)

    prices = [
        LabeledPrice(label=f"Пицца {pizza_name} ({pizza_size})", amount=pizza_price)
    ]

    if drink and drink not in ("Без напитка", "Неизвестно"):
        prices.append(LabeledPrice(label=f"Напиток: {drink}", amount=drink_price))

    order_payload = json.dumps(
        {
            "tid": callback.from_user.id,
            "p": pizza_name[:10],
            "s": pizza_size[:1],
            "d": drink[:5] if drink not in ("Без напитка", "Неизвестно") else "none",
        }
    )

    provider_token = os.getenv("YOOKASSA_TOKEN")
    if not provider_token:
        raise ValueError("YOOKASSA_TOKEN environment variable is not set")

    try:
        await bot.send_invoice(
            chat_id=callback.message.chat.id,
            title="Pizza Order",
            description=f"Pizza: {pizza_name}, Size: {pizza_size}, Drink: {drink}",
            payload=order_payload,
            provider_token=provider_token,
            currency="RUB",
            prices=prices,
        )

        # После успешной отправки счета
        await asyncio.gather(
            bot.answer_callback_query(callback.id),
            bot.delete_message(
                chat_id=callback.message.chat.id, message_id=callback.message.message_id
            ),
            state.set_state(Order.wait_for_payment),
        )

    except Exception as e:
        print(f"Error sending invoice: {e}")
        await bot.send_message(
            chat_id=callback.message.chat.id,
            text="Произошла ошибка при создании счета. Пожалуйста, попробуйте позже.",
        )
        await state.set_state(Order.wait_for_order_approve)
