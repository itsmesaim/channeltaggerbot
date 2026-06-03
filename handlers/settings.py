from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
import db

router = Router()


def get_selected(user_id):
    sel = db.get_active_selection(user_id)
    if not sel:
        return None, "No channel selected. Use /setchannel @channel first."
    ch = db.get_channel_by_id(sel)
    if not ch:
        return None, "Selected channel not found. Use /setchannel again."
    if ch["user_id"] != user_id:
        return None, "Not your channel."
    return ch, None


@router.message(Command("footer"))
async def cmd_footer(msg: Message):
    args = msg.text.split(maxsplit=1)
    if len(args) < 2:
        await msg.answer("Usage: /footer <any text or URL>")
        return
    ch, err = get_selected(msg.from_user.id)
    if err:
        await msg.answer(err)
        return
    db.update_channel_field(ch["channel_id"], "footer", args[1].strip())
    await msg.answer(
        f"Footer updated for **{ch['channel_name']}**:\n\n`{args[1].strip()}`",
        parse_mode="Markdown",
    )


@router.message(Command("header"))
async def cmd_header(msg: Message):
    args = msg.text.split(maxsplit=1)
    if len(args) < 2:
        await msg.answer("Usage: /header <any text or URL>")
        return
    ch, err = get_selected(msg.from_user.id)
    if err:
        await msg.answer(err)
        return
    db.update_channel_field(ch["channel_id"], "header", args[1].strip())
    await msg.answer(
        f"Header updated for **{ch['channel_name']}**:\n\n`{args[1].strip()}`",
        parse_mode="Markdown",
    )


@router.message(Command("mode"))
async def cmd_mode(msg: Message):
    args = msg.text.split(maxsplit=1)
    if len(args) < 2 or args[1].strip() not in ("header", "footer", "both"):
        await msg.answer("Usage: /mode footer | header | both")
        return
    ch, err = get_selected(msg.from_user.id)
    if err:
        await msg.answer(err)
        return
    db.update_channel_field(ch["channel_id"], "mode", args[1].strip())
    await msg.answer(
        f"Mode for **{ch['channel_name']}** set to `{args[1].strip()}`.",
        parse_mode="Markdown",
    )


@router.message(Command("preview"))
async def cmd_preview(msg: Message):
    ch, err = get_selected(msg.from_user.id)
    if err:
        await msg.answer(err)
        return
    sample = "Your post content goes here..."
    result = build_text(sample, ch["header"], ch["footer"], ch["mode"])
    await msg.answer(
        f"**Preview for {ch['channel_name']}:**\n\n{result}", parse_mode="Markdown"
    )


def build_text(original, header, footer, mode):
    parts = []
    if mode in ("header", "both") and header:
        parts.append(header)
    if original:
        parts.append(original)
    if mode in ("footer", "both") and footer:
        parts.append(footer)
    return "\n\n".join(parts).strip()
