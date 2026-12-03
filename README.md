# SBZG168

SBZG168 is a Telegram basketball-history utility bot. It helps users explore player profiles, NBA history, regular-season MVP winners, NBA champions, and short basketball quizzes.

## Features

- **Player History:** Look up profiles and selected career highlights for featured basketball legends.
- **Awards & Records:** Browse NBA regular-season MVP winners from 2000–2024.
- **NBA Champions:** Browse NBA champions from 2000–2024.
- **NBA History:** Read a selection of important milestones from the sport.
- **Basketball Quiz:** Answer multiple-choice basketball history questions.
- **Random History Fact:** Get a random fact from the bot's curated reference list.

## Requirements

- Python 3.10 or newer
- A Telegram bot token from [@BotFather](https://t.me/BotFather)

## Run locally

1. Clone this repository.
2. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Set your Telegram bot token as an environment variable named `BOT_TOKEN`.

   macOS / Linux:

   ```bash
   export BOT_TOKEN="YOUR_TELEGRAM_BOT_TOKEN"
   ```

   Windows PowerShell:

   ```powershell
   $env:BOT_TOKEN="YOUR_TELEGRAM_BOT_TOKEN"
   ```

4. Start the bot:

   ```bash
   python bot.py
   ```

## Deploy on Render

Create a **Background Worker** and connect this repository.

- **Runtime:** Python
- **Build command:** `pip install -r requirements.txt`
- **Start command:** `python bot.py`
- **Environment variable:** `BOT_TOKEN` = your token from @BotFather

Keep the token private. Do not paste it into source code or commit it to GitHub. Run only one polling instance for this bot at a time to avoid Telegram's `409 Conflict` error.

## Commands

- `/start` — Open the main menu
- `/help` — Show help
- `/player` — Search the featured player profiles
- `/mvp` — Show the regular-season MVP list
- `/champions` — Show NBA champions
- `/quiz` — Start a basketball quiz

## Data notes

This first version uses a small, offline, hand-curated reference dataset. It does not connect to a live sports API and does not provide live scores or up-to-the-minute statistics. The MVP and champions lists currently cover 2000–2024; update the data in `bot.py` when adding later seasons. Player profiles and history facts are selected highlights, not complete statistical records.

## Project files

- `bot.py` — Telegram bot and curated basketball reference data
- `requirements.txt` — Python dependency
- `README.md` — Setup and deployment instructions
- `.gitignore` — Files excluded from Git
