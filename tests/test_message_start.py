import pytest
from unittest.mock import AsyncMock
from aiogram import Bot
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Message, User, Chat
from bot.handlers.message_start import router
from bot.domain.fsm import Order


@pytest.mark.asyncio
async def test_message_start_handler():
    message = Message(
        message_id=1,
        date=1640995200,
        chat=Chat(id=12345, type="private"),
        text="/start",
        from_user=User(id=12345, is_bot=False, first_name="Test"),
        bot=AsyncMock(spec=Bot),
    )

    storage = MemoryStorage()
    state = FSMContext(storage=storage, key="test_key")

    bot = AsyncMock(spec=Bot)
    bot.send_message = AsyncMock()

    data = {"state": state, "bot": bot}

    # Получаем хэндлер из router
    handler = None
    for handler_info in router.message.handlers:
        if await handler_info.check(message, data):
            handler = handler_info.callback
            break

    if handler:
        await handler(message, **data)

    assert await state.get_state() == Order.wait_for_pizza_name

    assert bot.send_message.call_count == 2

    first_call = bot.send_message.call_args_list[0]
    assert "ПРИВЕТСТВУЕМ" in first_call.kwargs["text"]

    second_call = bot.send_message.call_args_list[1]
    assert "выберите тип пиццы" in second_call.kwargs["text"]
