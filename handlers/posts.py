import logging
from aiogram import Router
from aiogram.types import Message
import db

router = Router()
logger = logging.getLogger(__name__)


def build_text(original, header, footer, mode):
    parts = []
    if mode in ("header", "both") and header:
        parts.append(header)
    if original:
        parts.append(original)
    if mode in ("footer", "both") and footer:
        parts.append(footer)
    return "\n\n".join(parts).strip()


@router.channel_post()
async def handle_channel_post(msg: Message):
    ch = db.get_channel_by_id(msg.chat.id)
    if not ch or not ch["enabled"]:
        return

    mode = ch["mode"]
    header = ch["header"] or ""
    footer = ch["footer"] or ""

    if not header and not footer:
        return

    current_text = msg.text or msg.caption or ""
    new_text = build_text(current_text, header, footer, mode)

    if new_text == current_text:
        logger.info("No change needed, skipping edit")
        return

    try:
        if msg.text:
            await msg.bot.edit_message_text(
                chat_id=msg.chat.id, message_id=msg.message_id, text=new_text
            )
        else:
            await msg.bot.edit_message_caption(
                chat_id=msg.chat.id, message_id=msg.message_id, caption=new_text
            )
        logger.info(f"Edited msg {msg.message_id} in {msg.chat.title}")
    except Exception as e:
        logger.error(f"Failed msg {msg.message_id} in {msg.chat.title}: {e}")
