import logging
import os
import random
from html import escape

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.constants import ParseMode
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

BOT_NAME = "SBZG168"

# Curated reference data. This is an offline knowledge bot, not a live statistics feed.
PLAYERS = {
    "michael jordan": {
        "name": "Michael Jordan",
        "years": "1984–1993, 1995–1998, 2001–2003",
        "teams": "Chicago Bulls, Washington Wizards",
        "position": "Shooting guard",
        "facts": [
            "Won six NBA championships with the Chicago Bulls.",
            "Was a five-time NBA Most Valuable Player.",
            "Won six NBA Finals MVP awards.",
            "Was named NBA Defensive Player of the Year in 1988.",
        ],
    },
    "lebron james": {
        "name": "LeBron James",
        "years": "2003–present",
        "teams": "Cleveland Cavaliers, Miami Heat, Los Angeles Lakers",
        "position": "Forward",
        "facts": [
            "Has won four NBA championships.",
            "Is a four-time NBA Most Valuable Player.",
            "Won the 2008 scoring title.",
            "Became the NBA's all-time regular-season scoring leader in 2023.",
        ],
    },
    "kobe bryant": {
        "name": "Kobe Bryant",
        "years": "1996–2016",
        "teams": "Los Angeles Lakers",
        "position": "Shooting guard",
        "facts": [
            "Won five NBA championships with the Lakers.",
            "Was the 2008 NBA Most Valuable Player.",
            "Won two NBA Finals MVP awards.",
            "Scored 81 points in a game against Toronto in January 2006.",
        ],
    },
    "shaquille oneal": {
        "name": "Shaquille O'Neal",
        "years": "1992–2011",
        "teams": "Orlando Magic, Los Angeles Lakers, Miami Heat and others",
        "position": "Center",
        "facts": [
            "Won four NBA championships.",
            "Was the 1999–00 NBA Most Valuable Player.",
            "Won three consecutive Finals MVP awards from 2000 to 2002.",
        ],
    },
    "magic johnson": {
        "name": "Magic Johnson",
        "years": "1979–1991, 1996",
        "teams": "Los Angeles Lakers",
        "position": "Point guard",
        "facts": [
            "Won five NBA championships.",
            "Was a three-time NBA Most Valuable Player.",
            "Won three NBA Finals MVP awards.",
            "Was a central figure in the Lakers' Showtime era.",
        ],
    },
    "larry bird": {
        "name": "Larry Bird",
        "years": "1979–1992",
        "teams": "Boston Celtics",
        "position": "Forward",
        "facts": [
            "Won three NBA championships.",
            "Won three consecutive regular-season MVP awards from 1984 to 1986.",
            "Was the 1984 and 1986 NBA Finals MVP.",
        ],
    },
    "tim duncan": {
        "name": "Tim Duncan",
        "years": "1997–2016",
        "teams": "San Antonio Spurs",
        "position": "Power forward / center",
        "facts": [
            "Won five NBA championships.",
            "Was a two-time NBA Most Valuable Player.",
            "Won three NBA Finals MVP awards.",
        ],
    },
    "stephen curry": {
        "name": "Stephen Curry",
        "years": "2009–present",
        "teams": "Golden State Warriors",
        "position": "Point guard",
        "facts": [
            "Has won four NBA championships.",
            "Was the first player to win the regular-season MVP unanimously.",
            "Won the 2015–16 and 2020–21 scoring titles.",
            "Is widely associated with the modern high-volume three-point era.",
        ],
    },
    "kevin durant": {
        "name": "Kevin Durant",
        "years": "2007–present",
        "teams": "Oklahoma City / Seattle, Golden State, Brooklyn, Phoenix and others",
        "position": "Forward",
        "facts": [
            "Won the 2013–14 NBA Most Valuable Player award.",
            "Won two NBA championships and two Finals MVP awards with Golden State.",
            "Won four NBA scoring titles.",
        ],
    },
    "hakeem olajuwon": {
        "name": "Hakeem Olajuwon",
        "years": "1984–2002",
        "teams": "Houston Rockets, Toronto Raptors",
        "position": "Center",
        "facts": [
            "Led Houston to back-to-back championships in 1994 and 1995.",
            "Was the 1993–94 NBA Most Valuable Player.",
            "Won two Finals MVP awards.",
            "Won Defensive Player of the Year in 1993 and 1994.",
        ],
    },
    "dirk nowitzki": {
        "name": "Dirk Nowitzki",
        "years": "1998–2019",
        "teams": "Dallas Mavericks",
        "position": "Forward",
        "facts": [
            "Led Dallas to its first NBA championship in 2011.",
            "Was the 2006–07 NBA Most Valuable Player.",
            "Was the 2011 NBA Finals MVP.",
        ],
    },
    "giannis antetokounmpo": {
        "name": "Giannis Antetokounmpo",
        "years": "2013–present",
        "teams": "Milwaukee Bucks",
        "position": "Forward",
        "facts": [
            "Won consecutive regular-season MVP awards in 2019 and 2020.",
            "Led Milwaukee to the 2021 NBA championship.",
            "Was the 2021 NBA Finals MVP.",
        ],
    },
}

# Regular-season MVP winners, listed by the season-ending year.
MVP_WINNERS = {
    2000: "Shaquille O'Neal", 2001: "Allen Iverson",
    2002: "Tim Duncan", 2003: "Tim Duncan", 2004: "Kevin Garnett",
    2005: "Steve Nash", 2006: "Steve Nash", 2007: "Dirk Nowitzki",
    2008: "Kobe Bryant", 2009: "LeBron James", 2010: "LeBron James",
    2011: "Derrick Rose", 2012: "LeBron James", 2013: "LeBron James",
    2014: "Kevin Durant", 2015: "Stephen Curry", 2016: "Stephen Curry",
    2017: "Russell Westbrook", 2018: "James Harden", 2019: "Giannis Antetokounmpo",
    2020: "Giannis Antetokounmpo", 2021: "Nikola Jokić",
    2022: "Nikola Jokić", 2023: "Joel Embiid", 2024: "Nikola Jokić",
}

# NBA champions by the year the Finals ended.
CHAMPIONS = {
    2000: "Los Angeles Lakers", 2001: "Los Angeles Lakers",
    2002: "Los Angeles Lakers", 2003: "San Antonio Spurs",
    2004: "Detroit Pistons", 2005: "San Antonio Spurs",
    2006: "Miami Heat", 2007: "San Antonio Spurs",
    2008: "Boston Celtics", 2009: "Los Angeles Lakers",
    2010: "Los Angeles Lakers", 2011: "Dallas Mavericks",
    2012: "Miami Heat", 2013: "Miami Heat", 2014: "San Antonio Spurs",
    2015: "Golden State Warriors", 2016: "Cleveland Cavaliers",
    2017: "Golden State Warriors", 2018: "Golden State Warriors",
    2019: "Toronto Raptors", 2020: "Los Angeles Lakers",
    2021: "Milwaukee Bucks", 2022: "Golden State Warriors",
    2023: "Denver Nuggets", 2024: "Boston Celtics",
}

QUIZ_QUESTIONS = [
    {
        "q": "Which team won the first NBA championship in 1947?",
        "options": ["Boston Celtics", "Philadelphia Warriors", "Minneapolis Lakers", "New York Knicks"],
        "answer": 1,
        "explain": "The Philadelphia Warriors defeated the Chicago Stags in the 1947 BAA Finals. The BAA later became the NBA.",
    },
    {
        "q": "Who won the NBA MVP award in the 2007–08 season?",
        "options": ["LeBron James", "Steve Nash", "Kobe Bryant", "Kevin Garnett"],
        "answer": 2,
        "explain": "Kobe Bryant won his only regular-season MVP award in 2008.",
    },
    {
        "q": "Which player scored 100 points in one NBA game?",
        "options": ["Kareem Abdul-Jabbar", "Wilt Chamberlain", "Michael Jordan", "Kobe Bryant"],
        "answer": 1,
        "explain": "Wilt Chamberlain scored 100 points for the Philadelphia Warriors on March 2, 1962.",
    },
    {
        "q": "Which team completed the 2015–16 regular season with a record 73 wins?",
        "options": ["Chicago Bulls", "Golden State Warriors", "Los Angeles Lakers", "San Antonio Spurs"],
        "answer": 1,
        "explain": "The Golden State Warriors finished 2015–16 with a 73–9 regular-season record.",
    },
    {
        "q": "Who was the first unanimous NBA regular-season MVP?",
        "options": ["Michael Jordan", "LeBron James", "Stephen Curry", "Shaquille O'Neal"],
        "answer": 2,
        "explain": "Stephen Curry received every first-place vote for the 2015–16 MVP award.",
    },
    {
        "q": "Which franchise drafted Tim Duncan first overall in 1997?",
        "options": ["Boston Celtics", "San Antonio Spurs", "Orlando Magic", "Vancouver Grizzlies"],
        "answer": 1,
        "explain": "San Antonio selected Tim Duncan with the first pick in the 1997 NBA Draft.",
    },
]

HISTORY_FACTS = [
    "The NBA was founded in 1946 as the Basketball Association of America (BAA). It adopted the NBA name in 1949.",
    "The Boston Celtics won eight consecutive NBA championships from 1959 through 1966.",
    "The three-point line was introduced in the NBA for the 1979–80 season.",
    "Wilt Chamberlain scored 100 points in a game on March 2, 1962.",
    "The Toronto Raptors became the first team based outside the United States to win the NBA championship in 2019.",
    "The 1992 United States men's Olympic basketball team became known as the Dream Team.",
]


def main_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🏀 Player History", callback_data="players"),
         InlineKeyboardButton("🏆 Awards & Records", callback_data="awards")],
        [InlineKeyboardButton("📚 NBA History", callback_data="history"),
         InlineKeyboardButton("🧠 Basketball Quiz", callback_data="quiz")],
        [InlineKeyboardButton("📅 Random History Fact", callback_data="fact")],
    ])


def back_menu():
    return InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Main Menu", callback_data="menu")]])


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.pop("waiting_for_player", None)
    welcome = (
        "🏀 <b>Welcome to SBZG168!</b>\n\n"
        "Explore basketball history, legendary players, career achievements, "
        "NBA champions, major awards and memorable moments.\n\n"
        "Choose a section to get started."
    )
    await update.effective_message.reply_text(
        welcome, parse_mode=ParseMode.HTML, reply_markup=main_menu()
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
        "<b>How to use SBZG168</b>\n\n"
        "/start - Open the main menu\n"
        "/player - Search for a player\n"
        "/mvp - Browse regular-season MVP winners\n"
        "/champions - Browse NBA champions\n"
        "/quiz - Start a basketball quiz\n"
        "/help - Show these instructions",
        parse_mode=ParseMode.HTML,
        reply_markup=main_menu(),
    )


async def prompt_player(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["waiting_for_player"] = True
    await update.effective_message.reply_text(
        "🔎 Send a player's name to look up their profile.\n\n"
        "Try Michael Jordan, Kobe Bryant, LeBron James or Stephen Curry.",
        reply_markup=back_menu(),
    )


async def show_player(update: Update, context: ContextTypes.DEFAULT_TYPE, query: str):
    normalized = " ".join(query.lower().replace(".", "").split())
    key = normalized.replace("'", "")
    # Allow common spelling of Shaquille O'Neal.
    if key in ("shaq", "shaquille oneal", "shaquille o neal"):
        key = "shaquille oneal"
    player = PLAYERS.get(key)
    if not player:
        matches = [p["name"] for p in PLAYERS.values() if normalized in p["name"].lower()]
        if len(matches) == 1:
            player = next(p for p in PLAYERS.values() if p["name"] == matches[0])
    if not player:
        await update.effective_message.reply_text(
            "I couldn't find that player in the current reference library. "
            "Try a name such as Michael Jordan, Kobe Bryant, Hakeem Olajuwon or Giannis Antetokounmpo.",
            reply_markup=back_menu(),
        )
        return
    facts = "\n".join(f"• {escape(fact)}" for fact in player["facts"])
    text = (
        f"🏀 <b>{escape(player['name'])}</b>\n\n"
        f"<b>Position:</b> {escape(player['position'])}\n"
        f"<b>Teams:</b> {escape(player['teams'])}\n"
        f"<b>Playing years:</b> {escape(player['years'])}\n\n"
        f"<b>Career highlights</b>\n{facts}"
    )
    await update.effective_message.reply_text(
        text, parse_mode=ParseMode.HTML, reply_markup=back_menu()
    )


async def show_mvp(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lines = [f"<b>{year}</b> — {escape(name)}" for year, name in sorted(MVP_WINNERS.items(), reverse=True)]
    await update.effective_message.reply_text(
        "🏆 <b>NBA Regular-Season MVP Winners</b>\n"
        "<i>Season-ending year · 2000–2024 reference list</i>\n\n"
        + "\n".join(lines),
        parse_mode=ParseMode.HTML,
        reply_markup=back_menu(),
    )


async def show_champions(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lines = [f"<b>{year}</b> — {escape(name)}" for year, name in sorted(CHAMPIONS.items(), reverse=True)]
    await update.effective_message.reply_text(
        "🏆 <b>NBA Champions</b>\n"
        "<i>Finals year · 2000–2024 reference list</i>\n\n"
        + "\n".join(lines),
        parse_mode=ParseMode.HTML,
        reply_markup=back_menu(),
    )


async def start_quiz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    question = random.choice(QUIZ_QUESTIONS)
    context.user_data["quiz_question"] = question
    keyboard = [
        [InlineKeyboardButton(option, callback_data=f"answer:{index}")]
        for index, option in enumerate(question["options"])
    ]
    await update.effective_message.reply_text(
        f"🧠 <b>Basketball Quiz</b>\n\n{escape(question['q'])}",
        parse_mode=ParseMode.HTML,
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "menu":
        context.user_data.pop("waiting_for_player", None)
        await query.edit_message_text(
            "🏀 <b>SBZG168 Main Menu</b>\n\nChoose a section:",
            parse_mode=ParseMode.HTML,
            reply_markup=main_menu(),
        )
    elif data == "players":
        context.user_data["waiting_for_player"] = True
        await query.edit_message_text(
            "🔎 <b>Player History</b>\n\nSend a player's name to view their profile.\n"
            "Examples: Michael Jordan, Kobe Bryant, LeBron James, Hakeem Olajuwon.",
            parse_mode=ParseMode.HTML,
            reply_markup=back_menu(),
        )
    elif data == "awards":
        await query.edit_message_text(
            "🏆 <b>Awards & Records</b>\n\nChoose a record list:",
            parse_mode=ParseMode.HTML,
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("Regular-Season MVP Winners", callback_data="mvp")],
                [InlineKeyboardButton("NBA Champions", callback_data="champions")],
                [InlineKeyboardButton("⬅️ Main Menu", callback_data="menu")],
            ]),
        )
    elif data == "mvp":
        lines = [f"<b>{year}</b> — {escape(name)}" for year, name in sorted(MVP_WINNERS.items(), reverse=True)]
        await query.edit_message_text(
            "🏆 <b>NBA Regular-Season MVP Winners</b>\n"
            "<i>Season-ending year · 2000–2024</i>\n\n" + "\n".join(lines),
            parse_mode=ParseMode.HTML, reply_markup=back_menu(),
        )
    elif data == "champions":
        lines = [f"<b>{year}</b> — {escape(name)}" for year, name in sorted(CHAMPIONS.items(), reverse=True)]
        await query.edit_message_text(
            "🏆 <b>NBA Champions</b>\n"
            "<i>Finals year · 2000–2024</i>\n\n" + "\n".join(lines),
            parse_mode=ParseMode.HTML, reply_markup=back_menu(),
        )
    elif data == "history":
        await query.edit_message_text(
            "📚 <b>NBA History</b>\n\n"
            "• Founded in 1946 as the BAA\n"
            "• The NBA name was adopted in 1949\n"
            "• The three-point line arrived in 1979–80\n"
            "• The Celtics won eight straight titles from 1959 to 1966\n"
            "• The 1992 USA team became known as the Dream Team",
            parse_mode=ParseMode.HTML, reply_markup=back_menu(),
        )
    elif data == "quiz":
        question = random.choice(QUIZ_QUESTIONS)
        context.user_data["quiz_question"] = question
        keyboard = [
            [InlineKeyboardButton(option, callback_data=f"answer:{index}")]
            for index, option in enumerate(question["options"])
        ]
        await query.edit_message_text(
            f"🧠 <b>Basketball Quiz</b>\n\n{escape(question['q'])}",
            parse_mode=ParseMode.HTML,
            reply_markup=InlineKeyboardMarkup(keyboard),
        )
    elif data.startswith("answer:"):
        question = context.user_data.get("quiz_question")
        if not question:
            await query.edit_message_text("Start a new quiz from the main menu.", reply_markup=back_menu())
            return
        try:
            selected = int(data.split(":", 1)[1])
        except ValueError:
            return
        correct = selected == question["answer"]
        result = "✅ <b>Correct!</b>" if correct else (
            f"❌ <b>Not quite.</b> The answer is <b>{escape(question['options'][question['answer']])}</b>."
        )
        await query.edit_message_text(
            f"{result}\n\n{escape(question['explain'])}",
            parse_mode=ParseMode.HTML,
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔄 Another Question", callback_data="quiz")],
                [InlineKeyboardButton("⬅️ Main Menu", callback_data="menu")],
            ]),
        )
        context.user_data.pop("quiz_question", None)
    elif data == "fact":
        await query.edit_message_text(
            "📅 <b>Basketball History Fact</b>\n\n" + escape(random.choice(HISTORY_FACTS)),
            parse_mode=ParseMode.HTML,
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🎲 Another Fact", callback_data="fact")],
                [InlineKeyboardButton("⬅️ Main Menu", callback_data="menu")],
            ]),
        )


async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("waiting_for_player"):
        context.user_data["waiting_for_player"] = False
        await show_player(update, context, update.effective_message.text.strip())
    else:
        await update.effective_message.reply_text(
            "Use the menu below to explore basketball history, player profiles, awards and quizzes.",
            reply_markup=main_menu(),
        )


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    logger.exception("An error occurred while handling an update:", exc_info=context.error)


def main():
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise RuntimeError("BOT_TOKEN is missing. Add your Telegram bot token as an environment variable.")
    application = Application.builder().token(token).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("player", prompt_player))
    application.add_handler(CommandHandler("mvp", show_mvp))
    application.add_handler(CommandHandler("champions", show_champions))
    application.add_handler(CommandHandler("quiz", start_quiz))
    application.add_handler(CallbackQueryHandler(handle_callback))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler))
    application.add_error_handler(error_handler)
    logger.info("%s is starting...", BOT_NAME)
    application.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
