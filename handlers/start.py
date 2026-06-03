from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
import db
import logging

logger = logging.getLogger(__name__)
router = Router()

FORCE_JOIN_CHANNEL = -1002028637500
CHANNEL_INVITE_LINK = "https://t.me/+your_invite_link"  # replace


def main_menu_kb():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Add Channel", callback_data="guide_add")],
            [InlineKeyboardButton(text="My Channels", callback_data="my_channels")],
            [InlineKeyboardButton(text="Help", callback_data="help")],
            [InlineKeyboardButton(text="Support", url="https://t.me/hellopeter3")],
        ]
    )


@router.message(Command("start"))
async def cmd_start(msg: Message):
    db.upsert_user(msg.from_user.id, msg.from_user.username)
    logger.info(f"User {msg.from_user.id} (@{msg.from_user.username}) started bot")
    await msg.answer(
        f"👋 Hey **{msg.from_user.first_name}**\n\n"
        "I auto-add headers and footers to every post in your channels.\n\n"
        "What do you want to do?",
        reply_markup=main_menu_kb(),
    )


@router.callback_query(F.data == "check_join")
async def check_join(cb: CallbackQuery):
    try:
        member = await cb.bot.get_chat_member(FORCE_JOIN_CHANNEL, cb.from_user.id)
        if member.status in ("left", "kicked", "banned"):
            raise Exception("still not joined")
        db.upsert_user(cb.from_user.id, cb.from_user.username)
        logger.info(f"User {cb.from_user.id} verified join and started")
        await cb.message.edit_text(
            f"Welcome **{cb.from_user.first_name}**! You're in.\n\nWhat do you want to do?",
            reply_markup=main_menu_kb(),
        )
    except Exception:
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="Join Channel", url=CHANNEL_INVITE_LINK)],
                [InlineKeyboardButton(text="I Joined", callback_data="check_join")],
            ]
        )
        await cb.answer("You have not joined yet.", show_alert=True)


@router.callback_query(F.data == "guide_add")
async def guide_add(cb: CallbackQuery):
    await cb.message.edit_text(
        "**How to add a channel:**\n\n"
        "1. Add me to your channel as admin\n"
        "2. Give me **Edit Messages** permission\n"
        "3. Send /addchannel @username\n"
        "   or /addchannel '- channelID' for private channels(ex: -100211627300)\n\n"
        "Then configure header/footer from the channel settings.",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="Back", callback_data="back_home")]
            ]
        ),
    )
    await cb.answer()


@router.callback_query(F.data == "help")
async def help_cb(cb: CallbackQuery):
    await cb.message.edit_text(
        "**All Commands:**\n\n"
        "/addchannel @channel or ID — Register channel\n"
        "/setchannel @channel or ID — Select to configure\n"
        "/footer text — Set footer\n"
        "/header text — Set header\n"
        "/mode footer|header|both\n"
        "/preview — Preview post\n"
        "/list — All your channels\n"
        "/toggle @channel — Enable/disable\n"
        "/remove @channel — Delete config",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="Back", callback_data="back_home")]
            ]
        ),
    )
    await cb.answer()


@router.callback_query(F.data == "back_home")
async def back_home(cb: CallbackQuery):
    await cb.message.edit_text("What do you want to do?", reply_markup=main_menu_kb())
    await cb.answer()


@router.callback_query(F.data == "my_channels")
async def my_channels_cb(cb: CallbackQuery):
    channels = db.get_user_channels(cb.from_user.id)
    if not channels:
        await cb.message.edit_text(
            "You have no channels yet.",
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(
                            text="Add Channel", callback_data="guide_add"
                        )
                    ],
                    [InlineKeyboardButton(text="Back", callback_data="back_home")],
                ]
            ),
        )
        await cb.answer()
        return

    lines = ["**Your Channels:**\n"]
    for ch in channels:
        status = "ON" if ch["enabled"] else "OFF"
        lines.append(
            f"**{ch['channel_name']}** [{status}]\n"
            f"  Mode: `{ch['mode']}`\n"
            f"  Header: `{ch['header'] or '—'}`\n"
            f"  Footer: `{ch['footer'] or '—'}`\n"
        )
    await cb.message.edit_text(
        "\n".join(lines),
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="Back", callback_data="back_home")]
            ]
        ),
    )
    await cb.answer()
