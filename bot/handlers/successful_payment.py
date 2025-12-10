import asyncio
import json
from aiogram import Bot, Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, SuccessfulPayment
from bot.domain.fsm import Order

router = Router()


@router.message(F.successful_payment)
async def successful_payment_handler(
    message: Message,
    bot: Bot,
    state: FSMContext,
) -> None:
    successful_payment: SuccessfulPayment = message.successful_payment

    payload = json.loads(successful_payment.invoice_payload)
    pizza_name = payload.get("p", "Unknown")
    pizza_size_mapping = {
        "Маленькая (25cm)": "Маленькая",
        "Средняя (30cm)": "Средняя",
        "Большая (35cm)": "Большая",
        "Огромная (40cm)": "Огромная",
    }
    pizza_size = pizza_size_mapping.get(payload.get("s", "Unknown"), "Неизвестно")
    drink_mapping = {
        "none": "Без напитка",
        "coca": "Coca-Cola",
        "pepsi": "Pepsi",
        "apple": "Яблочный сок",
        "orange": "Апельсиновый сок",
        "water": "Вода",
        "tea": "Холодный чай",
    }
    drink = drink_mapping.get(payload.get("d", "none"), "Неизвестно")

    order_confirmation = f"""✅ **Ваш заказ принят!**
🍕 **Состав заказа:**
• Пицца: {pizza_name}
• Размер: {pizza_size}
• Напиток: {drink}

💳 Оплата успешно прошла — спасибо, что выбрали нас!  
🔥 Ваш заказ уже готовится и скоро будет доставлен.

Чтобы оформить новый заказ, отправьте команду **/start**."""

    await asyncio.gather(
        state.set_state(Order.order_finished),
        bot.send_message(
            chat_id=message.chat.id,
            text=order_confirmation,
            parse_mode="Markdown",
        ),
    )
