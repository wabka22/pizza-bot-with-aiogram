import pytest
from unittest.mock import AsyncMock
from aiogram import Bot
from aiogram.types import Message, User, Chat
from bot.middlewares.persist_update_and_ensure_user_exists import (
    PersistUpdateAndEnsureUserExistsMiddleware,
)
from bot.domain.storage import Storage


@pytest.mark.asyncio
async def test_ensure_user_exists_middleware():
    message = Message(
        message_id=1,
        date=1640995200,
        chat=Chat(id=12345, type="private"),
        text="Test message",
        from_user=User(id=12345, is_bot=False, first_name="Test"),
        bot=AsyncMock(spec=Bot),
    )

    mock_storage = AsyncMock(spec=Storage)
    mock_storage.ensure_user_exists = AsyncMock()
    mock_storage.persist_update = AsyncMock()

    middleware = PersistUpdateAndEnsureUserExistsMiddleware(mock_storage)
    handler = AsyncMock()

    data = {"bot": AsyncMock(), "event_from_user": message.from_user}

    await middleware(handler, message, data)

    mock_storage.ensure_user_exists.assert_called_once_with(12345)
    mock_storage.persist_update.assert_called_once()
