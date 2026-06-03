from aiogram import BaseMiddleware
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from typing import Callable, Dict, Any, Awaitable

FORCE_JOIN_CHANNEL = -1002028637500
CHANNEL_INVITE_LINK = "https://t.me/+8dKviFq5AwQzZmM9"


class ForceJoinMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: Dict[str, Any],
    ) -> Any:
        # Skip check for channel posts
        if not event.from_user:
            return await handler(event, data)

        bot = data["bot"]
        user_id = event.from_user.id

        try:
            member = await bot.get_chat_member(FORCE_JOIN_CHANNEL, user_id)
            if member.status in ("left", "kicked", "banned"):
                raise Exception("Not a member")
        except Exception:
            kb = InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(
                            text="Join Channel", url=CHANNEL_INVITE_LINK
                        )
                    ],
                    [InlineKeyboardButton(text="I Joined", callback_data="check_join")],
                ]
            )
            await event.answer(
                "You need to join our channel to use this bot.", reply_markup=kb
            )
            return  # block handler

        return await handler(event, data)
