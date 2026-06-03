# ChannelTagger Bot

A Telegram bot that automatically adds headers and footers to every post in your channels. Works for text, photos, and videos. Supports multiple channels and multiple users.

Built with [aiogram 3](https://docs.aiogram.dev/) and SQLite.

---

## Features

- Auto-edit every post in your channel with a custom header, footer, or both
- Works with text posts, photos, videos, and any media with a caption
- Supports private channels via channel ID
- Multi-user — anyone can add their own channels
- Force join gate — users must join a channel before using the bot
- Per-channel toggle — enable or disable without losing config
- Inline keyboard UI — no need to memorize commands
- Persistent config via SQLite
- Logs to terminal and file for easy debugging

---

## Project Structure

```
taggerbot/
├── main.py                  # Entry point
├── db.py                    # SQLite helpers
├── handlers/
│   ├── __init__.py
│   ├── start.py             # /start, inline menus
│   ├── channels.py          # /addchannel, /list, /toggle, /remove
│   ├── settings.py          # /footer, /header, /mode, /preview
│   └── posts.py             # Channel post watcher (core logic)
├── middleware/
│   ├── __init__.py
│   └── force_join.py        # Force join middleware
├── .env                     # Secrets (not committed)
├── pyproject.toml           # uv dependencies
└── taggerbot.log            # Auto-generated log file
```

---

## Prerequisites

- Python 3.11+
- [uv](https://github.com/astral-sh/uv) package manager
- A Telegram bot token from [@BotFather](https://t.me/BotFather)

---

## Setup

**1. Clone the repo**

```bash
git clone https://github.com/yourusername/taggerbot.git
cd taggerbot
```

**2. Install uv** (if not already installed)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**3. Install dependencies**

```bash
uv sync
```

**4. Create your `.env` file**

```bash
cp .env.example .env
```

Edit `.env`:

```env
BOT_TOKEN=your_botfather_token_here
```

**5. Configure force join channel** (optional)

In `middleware/force_join.py` and `handlers/start.py`, update these two values:

```python
FORCE_JOIN_CHANNEL = -'Your channel ID'
CHANNEL_INVITE_LINK = "https://t.me/+your_invite_link"
```

If you don't want force join, remove the middleware line from `main.py`:

```python
# Remove or comment this line in main.py
dp.message.middleware(ForceJoinMiddleware())
```

**6. Run the bot**

```bash
uv run main.py
```

---

## Usage

### Adding a channel

1. Add the bot to your channel as admin
2. Give it **Edit Messages** permission
3. DM the bot and send `/addchannel @yourchannel`
4. For private channels use the channel ID: `/addchannel -1001234567890`

### Getting your channel ID

- Forward any message from the private channel to [@userinfobot](https://t.me/userinfobot)
- Or open the channel in [Telegram Web](https://web.telegram.org) — the ID is in the URL

### Configuring header and footer

```
/setchannel @yourchannel      select a channel to configure
/footer Join @yourchannel for more
/header Your header text or URL here
/mode footer                  footer | header | both
/preview                      see how posts will look
```

Footer and header accept any text, URLs, emojis, or multi-line content.

### All commands

| Command | Description |
|---|---|
| `/start` | Show main menu |
| `/addchannel @channel` | Register a channel |
| `/setchannel @channel` | Select channel to configure |
| `/footer <text>` | Set footer for selected channel |
| `/header <text>` | Set header for selected channel |
| `/mode footer\|header\|both` | Choose injection mode |
| `/preview` | Preview how a post will look |
| `/list` | Show all your channels |
| `/toggle @channel` | Enable or disable a channel |
| `/remove @channel` | Remove a channel from config |

---


**Watch live logs:**

```bash
tail -f taggerbot.log
# or
sudo journalctl -u taggerbot -f
```

---

## Environment Variables

| Variable | Description |
|---|---|
| `BOT_TOKEN` | Your bot token from BotFather |

---

## Built With

- [aiogram 3](https://docs.aiogram.dev/) — async Telegram bot framework
- [aiosqlite](https://aiosqlite.omnilib.dev/) — async SQLite
- [python-dotenv](https://pypi.org/project/python-dotenv/) — env file loading
- [uv](https://github.com/astral-sh/uv) — fast Python package manager

---

## Contributing

Pull requests are welcome. For major changes open an issue first.

---

## License

MIT

---

## Support

Telegram: [@hellopeter3](https://t.me/hellopeter3)