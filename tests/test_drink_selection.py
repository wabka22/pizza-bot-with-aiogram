import pytest
from unittest.mock import AsyncMock
from aiogram import Bot
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import CallbackQuery, User, Chat, Message
from bot.handlers.pizza_drinks import router
from bot.domain.fsm import Order


@pytest.mark.asyncio
async def test_drink_selection_handler():
    callback_query = CallbackQuery(
        id="test_callback_id",
        from_user=User(id=12345, is_bot=False, first_name="Test"),
        chat_instance="test_chat",
        data="drink_coca_cola",
        message=AsyncMock(
            spec=Message, message_id=100, chat=Chat(id=12345, type="private")
        ),
        bot=AsyncMock(spec=Bot),
    )

    storage = MemoryStorage()
    state = FSMContext(storage=storage, key="test_key")
    await state.set_state(Order.wait_for_drinks)
    await state.update_data(pizza_name="Margherita", pizza_size="Средняя (30cm)")

    bot = AsyncMock(spec=Bot)
    bot.send_message = AsyncMock()
    bot.answer_callback_query = AsyncMock()
    bot.delete_message = AsyncMock()

    data = {"state": state, "bot": bot}

    # Получаем хэндлер
    handler = None
    for handler_info in router.callback_query.handlers:
        if await handler_info.check(callback_query, data):
            handler = handler_info.callback
            break

    if handler:
        await handler(callback_query, **data)

    assert await state.get_state() == Order.wait_for_order_approve
    state_data = await state.get_data()
    assert state_data["drink"] == "Coca-Cola"

    bot.answer_callback_query.assert_called_once()
    bot.delete_message.assert_called_once()

    assert bot.send_message.call_count >= 1
