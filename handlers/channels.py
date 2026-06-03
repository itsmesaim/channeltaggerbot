from aiogram import Router, Bot
from aiogram.filters import Command
from aiogram.types import Message
import db

router = Router()


@router.message(Command("addchannel"))
async def cmd_add_channel(msg: Message, bot: Bot):
    args = msg.text.split(maxsplit=1)
    if len(args) < 2:
        await msg.answer("Usage: /addchannel @yourchannel")
        return

    channel_input = args[1].strip()

    try:
        chat = await bot.get_chat(channel_input)
    except Exception:
        await msg.answer(
            "Could not find that channel. Make sure the username is correct and I am added as admin."
        )
        return

    # Verify the user is actually an admin of that channel
    try:
        member = await bot.get_chat_member(chat.id, msg.from_user.id)
        if member.status not in ("administrator", "creator"):
            await msg.answer("You are not an admin of that channel.")
            return
    except Exception:
        await msg.answer(
            "Could not verify your admin status. Make sure I have admin rights in the channel."
        )
        return

    # Check bot itself is admin
    try:
        bot_member = await bot.get_chat_member(chat.id, (await bot.get_me()).id)
        if bot_member.status != "administrator":
            await msg.answer(
                f"I am not an admin in {chat.title}.\n"
                "Please give me **Edit Messages** admin permission first."
            )
            return
    except Exception:
        await msg.answer("Could not verify my own admin status in that channel.")
        return

    username = f"@{chat.username}" if chat.username else str(chat.id)
    added = db.add_channel(msg.from_user.id, chat.id, chat.title, username)

    if added:
        db.set_active_selection(msg.from_user.id, str(chat.id))
        await msg.answer(
            f"✅ **{chat.title}** registered!\n\n"
            f"Now set your footer:\n"
            f"`/footer Join {username} for more`\n\n"
            f"Or set a header:\n"
            f"`/header Your header text here`",
            parse_mode="Markdown",
        )
    else:
        await msg.answer(f"{chat.title} is already registered.")


@router.message(Command("setchannel"))
async def cmd_set_channel(msg: Message, bot: Bot):
    args = msg.text.split(maxsplit=1)
    if len(args) < 2:
        await msg.answer("Usage: /setchannel @yourchannel")
        return

    channel_input = args[1].strip()

    try:
        chat = await bot.get_chat(channel_input)
    except Exception:
        await msg.answer("Could not find that channel.")
        return

    # Make sure user owns this channel in our DB
    ch = db.get_channel_by_id(chat.id)
    if not ch or ch["user_id"] != msg.from_user.id:
        await msg.answer(
            "That channel is not registered under your account. Use /addchannel first."
        )
        return

    db.set_active_selection(msg.from_user.id, str(chat.id))
    await msg.answer(
        f"✅ Selected **{ch['channel_name']}**\n\n"
        f"Mode: `{ch['mode']}` | Status: {'ON' if ch['enabled'] else 'OFF'}\n"
        f"Header: `{ch['header'] or '—'}`\n"
        f"Footer: `{ch['footer'] or '—'}`\n\n"
        f"Use /footer, /header, /mode to configure.",
        parse_mode="Markdown",
    )


@router.message(Command("list"))
async def cmd_list(msg: Message):
    channels = db.get_user_channels(msg.from_user.id)
    if not channels:
        await msg.answer(
            "You have no channels registered. Use /addchannel @channel to add one."
        )
        return

    lines = ["**Your Channels:**\n"]
    for ch in channels:
        status = "ON" if ch["enabled"] else "OFF"
        lines.append(
            f"**{ch['channel_name']}** ({ch['username']}) [{status}]\n"
            f"  Mode: `{ch['mode']}`\n"
            f"  Header: `{ch['header'] or '—'}`\n"
            f"  Footer: `{ch['footer'] or '—'}`\n"
        )
    await msg.answer("\n".join(lines), parse_mode="Markdown")


@router.message(Command("toggle"))
async def cmd_toggle(msg: Message, bot: Bot):
    args = msg.text.split(maxsplit=1)
    if len(args) < 2:
        await msg.answer("Usage: /toggle @channel")
        return
    try:
        chat = await bot.get_chat(args[1].strip())
    except Exception:
        await msg.answer("Channel not found.")
        return

    ch = db.get_channel_by_id(chat.id)
    if not ch or ch["user_id"] != msg.from_user.id:
        await msg.answer("Not your channel.")
        return

    new_state = 0 if ch["enabled"] else 1
    db.update_channel_field(chat.id, "enabled", new_state)
    await msg.answer(
        f"**{ch['channel_name']}** is now {'ENABLED' if new_state else 'DISABLED'}.",
        parse_mode="Markdown",
    )


@router.message(Command("remove"))
async def cmd_remove(msg: Message, bot: Bot):
    args = msg.text.split(maxsplit=1)
    if len(args) < 2:
        await msg.answer("Usage: /remove @channel")
        return
    try:
        chat = await bot.get_chat(args[1].strip())
    except Exception:
        await msg.answer("Channel not found.")
        return

    ch = db.get_channel_by_id(chat.id)
    if not ch or ch["user_id"] != msg.from_user.id:
        await msg.answer("Not your channel.")
        return

    db.remove_channel(msg.from_user.id, chat.id)
    await msg.answer(f"Removed **{ch['channel_name']}**.", parse_mode="Markdown")
