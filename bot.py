"""
Jarvis Pricing Bot — v5 (deploy-ready)
Inline Telegram bot for SaaS pricing quotes with interactive +/- buttons.
Uzbek interface. Admins managed via Telegram commands.

LOCAL DEVELOPMENT:
  Paste your token in BOT_TOKEN_FALLBACK below, set OWNER_ID_FALLBACK to your ID,
  then: python -m pip install -r requirements.txt && python bot.py

DEPLOYMENT (Render / any cloud):
  Set environment variables instead — see DEPLOY.md
    BOT_TOKEN        = your token from @BotFather
    OWNER_ID         = your Telegram user ID
    INITIAL_ADMINS   = (optional) "456789012:Akmal,789012345:Dilnoza"
"""

import asyncio
import json
import logging
import os
from pathlib import Path

from aiogram import Bot, Dispatcher
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InlineQuery,
    InlineQueryResultArticle,
    InputTextMessageContent,
    Message,
)
from aiohttp import web


# ============================================================
# CONFIGURATION
# ============================================================
# In production, set these as environment variables on the host (Render, etc.).
# The "fallback" values below are ONLY used when env vars are missing (= local dev).

BOT_TOKEN_FALLBACK = "PASTE_YOUR_TOKEN_HERE_FOR_LOCAL_DEV"
OWNER_ID_FALLBACK = 7192909550

BOT_TOKEN = os.environ.get("BOT_TOKEN") or BOT_TOKEN_FALLBACK
OWNER_ID = int(os.environ.get("OWNER_ID") or OWNER_ID_FALLBACK)

# Branding
COMPANY_NAME = "Jarvis"
CONTACT = "@jarvis_support_100"

# Optional: pre-populate admin list on first run (when admins.json doesn't exist yet).
# Format:  "id:name,id:name"   e.g.  "456789012:Akmal,789012345:Dilnoza"
INITIAL_ADMINS = os.environ.get("INITIAL_ADMINS", "")

# Product catalog. Formula: total = (base_fee + per_unit_fee * units) * months
PRODUCTS = {
    "moizvonki": {
        "name": "Moizvonki",
        "unit_label": "device",
        "base_fee": 0,
        "per_unit_fee": 40_000,
        "min_units": 1,
        "min_months": 3,
    },
    "onlinepbx": {
        "name": "OnlinePBX",
        "unit_label": "user",
        "base_fee": 210_000,
        "per_unit_fee": 120_000,
        "min_units": 1,
        "min_months": 1,
    },
    "amocrm": {
        "name": "amoCRM",
        "unit_label": "user",
        "base_fee": 0,
        "per_unit_fee": 169_000,
        "min_units": 1,
        "min_months": 6,
    },
}

MAX_UNITS = 200
MAX_MONTHS = 60

ADMINS_FILE = Path(__file__).parent / "admins.json"

# Port for health endpoint. Render auto-injects PORT; locally defaults to 8080.
HTTP_PORT = int(os.environ.get("PORT", "8080"))

# ============================================================
# Uzbek labels
# ============================================================

UZ = {
    "users_label": "Foydalanuvchilar soni",
    "devices_label": "Qurilmalar soni",
    "period": "Muddat",
    "month": "oy",
    "platform_fee": "Platforma to'lovi",
    "per_user": "Bir foydalanuvchi uchun",
    "per_device": "Bir qurilma uchun",
    "product_price": "Platforma uchun umumiy summa:",
    "contact": "Aloqa uchun",
    "locked": "Taklif tasdiqlandi",
    "lock_button": "Tasdiqlash",
    "ta": "ta",
    "month_short": "oy",
    "access_denied_title": "Ruxsat berilmagan",
    "access_denied_desc": "Sizning Telegram ID: {uid}. Administratorga murojaat qiling.",
    "access_denied_msg": "Ruxsat berilmagan — {company} administratoriga murojaat qiling.",
    "no_match": "Mahsulot topilmadi",
    "available": "Mavjud mahsulotlar",
    "only_agent": "Faqat Jarvis xodimi ushbu taklifni o'zgartira oladi.",
    "min_units_msg": "Eng kamida {n} ta",
    "max_units_msg": "Eng ko'pi {n} ta",
    "min_months_msg": "{name} uchun eng kamida {n} oy",
    "max_months_msg": "Eng ko'pi {n} oy",
    "locked_toast": "Taklif tasdiqlandi",
    "welcome_title": "Salom",
    "welcome_intro": "Botdan foydalanish:",
    "welcome_steps": [
        "1. Mijoz bilan suhbatga o'ting",
        "2. Xabar maydoniga <code>@{username}</code> yozing",
        "3. Mahsulot kartasini tanlang",
        "4. + va − tugmalari yordamida foydalanuvchi va oy sonini sozlang",
        "5. Tasdiqlash uchun <b>Tasdiqlash</b> tugmasini bosing",
    ],
    "products_header": "Mavjud mahsulotlar:",
    "tip": "Maslahat: <code>@{username} amocrm 5 6</code> kabi oldindan yozish mumkin",
    "no_access_msg": (
        "Salom, {name}!\n\n"
        "Bu bot {company} xodimlari uchun.\n\n"
        "Sizning Telegram ID: <code>{uid}</code>\n\n"
        "Ruxsat olish uchun bu xabarni rahbaringizga yuboring:\n"
        "<code>/addadmin {uid} {name}</code>"
    ),
    "owner_only": "Bu buyruq faqat egasi uchun.",
    "admin_added": "✓ {name} (<code>{uid}</code>) qo'shildi.\nHozirgi adminlar soni: {count}",
    "admin_already": "{name} allaqachon admin ro'yxatida.",
    "admin_removed": "✓ <code>{uid}</code> olib tashlandi.",
    "admin_not_found": "Bu ID admin ro'yxatida emas.",
    "cant_remove_owner": "Egasini olib tashlab bo'lmaydi.",
    "admin_list_header": "<b>Hozirgi adminlar:</b>",
    "admin_list_empty": "Hech qanday admin qo'shilmagan. Faqat egasi botdan foydalana oladi.",
    "usage_addadmin": "Foydalanish:\n<code>/addadmin &lt;telegram_id&gt; [ism]</code>\n\nMisol:\n<code>/addadmin 456789012 Akmal</code>",
    "usage_removeadmin": "Foydalanish:\n<code>/removeadmin &lt;telegram_id&gt;</code>",
    "invalid_id": "ID raqam bo'lishi kerak (faqat sonlar).",
    "myid_msg": "Sizning Telegram ID: <code>{uid}</code>",
}

# ============================================================
# Bot logic — usually no need to edit below this line
# ============================================================

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)s  %(message)s")
log = logging.getLogger(__name__)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


# ----- Admin persistence -----

def parse_initial_admins(s: str) -> dict:
    out = {}
    for chunk in s.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        if ":" in chunk:
            uid_s, name = chunk.split(":", 1)
        else:
            uid_s, name = chunk, f"User {chunk}"
        try:
            out[int(uid_s.strip())] = name.strip()
        except ValueError:
            log.warning(f"Skipping invalid INITIAL_ADMINS entry: {chunk!r}")
    return out


def load_admins() -> dict:
    """Returns {telegram_id: name}. Seeds from INITIAL_ADMINS env var if file missing."""
    if ADMINS_FILE.exists():
        try:
            raw = json.loads(ADMINS_FILE.read_text(encoding="utf-8"))
            return {int(k): str(v) for k, v in raw.items()}
        except Exception as e:
            log.warning(f"Failed to load admins.json: {e}. Starting empty.")
            return {}
    seeded = parse_initial_admins(INITIAL_ADMINS)
    if seeded:
        log.info(f"Seeded {len(seeded)} admins from INITIAL_ADMINS env var")
        ADMINS_FILE.write_text(
            json.dumps({str(k): v for k, v in seeded.items()}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    return seeded


def save_admins() -> None:
    serializable = {str(k): v for k, v in admins.items()}
    ADMINS_FILE.write_text(json.dumps(serializable, ensure_ascii=False, indent=2), encoding="utf-8")


admins: dict[int, str] = load_admins()


def is_admin(uid: int) -> bool:
    return uid == OWNER_ID or uid in admins


def is_owner(uid: int) -> bool:
    return uid == OWNER_ID


# ----- Pricing -----

def fmt_som(n: int) -> str:
    return f"{n:,}".replace(",", " ") + " so'm"


def unit_label_plural(slug: str) -> str:
    return UZ["devices_label"] if PRODUCTS[slug]["unit_label"] == "device" else UZ["users_label"]


def per_unit_label(slug: str) -> str:
    return UZ["per_device"] if PRODUCTS[slug]["unit_label"] == "device" else UZ["per_user"]


def calculate(slug: str, units: int, months: int) -> dict:
    p = PRODUCTS[slug]
    units = max(units, p["min_units"])
    months = max(months, p["min_months"])
    total = (p["base_fee"] + p["per_unit_fee"] * units) * months
    return {"total": total, "units": units, "months": months}


def format_quote(slug: str, calc: dict, locked: bool = False) -> str:
    p = PRODUCTS[slug]
    lines = [
        f"<b>{COMPANY_NAME} — {p['name']}</b>",
        "",
        f"{unit_label_plural(slug)}: <b>{calc['units']}</b>",
        f"{UZ['period']}: <b>{calc['months']} {UZ['month']}</b>",
    ]
    if p["base_fee"] > 0:
        lines.append(f"{UZ['platform_fee']}: {fmt_som(p['base_fee'])} / {UZ['month']}")
    lines.append(f"{per_unit_label(slug)}: {fmt_som(p['per_unit_fee'])} / {UZ['month']}")
    lines += ["", f"<b>{UZ['product_price']}: {fmt_som(calc['total'])}</b>", "", f"{UZ['contact']}: {CONTACT}"]
    if locked:
        lines += ["", f"<i>{UZ['locked']}</i>"]
    return "\n".join(lines)


def make_keyboard(slug: str, units: int, months: int) -> InlineKeyboardMarkup:
    def cb(field, delta):
        return f"{field}{delta:+d}:{slug}:{units}:{months}"
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="−5", callback_data=cb("u", -5)),
            InlineKeyboardButton(text="−1", callback_data=cb("u", -1)),
            InlineKeyboardButton(text=f"{units} {UZ['ta']}", callback_data="noop"),
            InlineKeyboardButton(text="+1", callback_data=cb("u", +1)),
            InlineKeyboardButton(text="+5", callback_data=cb("u", +5)),
        ],
        [
            InlineKeyboardButton(text="−3", callback_data=cb("m", -3)),
            InlineKeyboardButton(text="−1", callback_data=cb("m", -1)),
            InlineKeyboardButton(text=f"{months} {UZ['month_short']}", callback_data="noop"),
            InlineKeyboardButton(text="+1", callback_data=cb("m", +1)),
            InlineKeyboardButton(text="+3", callback_data=cb("m", +3)),
        ],
        [InlineKeyboardButton(text=UZ["lock_button"], callback_data=f"lock:{slug}:{units}:{months}")],
    ])


# ----- Inline query -----

@dp.inline_query()
async def on_inline_query(query: InlineQuery):
    uid = query.from_user.id
    log.info(f"Inline query from {uid}: {query.query!r}")

    if not is_admin(uid):
        await query.answer(
            results=[InlineQueryResultArticle(
                id="denied",
                title=UZ["access_denied_title"],
                description=UZ["access_denied_desc"].format(uid=uid),
                input_message_content=InputTextMessageContent(
                    message_text=UZ["access_denied_msg"].format(company=COMPANY_NAME)
                ),
            )],
            cache_time=1, is_personal=True,
        )
        return

    parts = query.query.strip().lower().split()
    name_filter = parts[0] if parts else ""
    try:
        units_arg = int(parts[1]) if len(parts) > 1 else None
    except ValueError:
        units_arg = None
    try:
        months_arg = int(parts[2]) if len(parts) > 2 else None
    except ValueError:
        months_arg = None

    results = []
    for slug, p in PRODUCTS.items():
        if name_filter and name_filter not in slug and name_filter not in p["name"].lower():
            continue
        units = units_arg if units_arg is not None else p["min_units"]
        months = months_arg if months_arg is not None else p["min_months"]
        calc = calculate(slug, units, months)
        results.append(InlineQueryResultArticle(
            id=slug,
            title=p["name"],
            description=f"{calc['units']} {UZ['ta']} · {calc['months']} {UZ['month']} · {fmt_som(calc['total'])}",
            input_message_content=InputTextMessageContent(
                message_text=format_quote(slug, calc), parse_mode="HTML",
            ),
            reply_markup=make_keyboard(slug, calc["units"], calc["months"]),
        ))

    if not results:
        results.append(InlineQueryResultArticle(
            id="nomatch",
            title=UZ["no_match"],
            description=f"{UZ['available']}: {', '.join(PRODUCTS.keys())}",
            input_message_content=InputTextMessageContent(
                message_text=f"{UZ['available']}: {', '.join(PRODUCTS.keys())}"
            ),
        ))

    await query.answer(results=results, cache_time=1, is_personal=True)


# ----- Callback (+/- buttons & lock) -----

@dp.callback_query()
async def on_callback(cb: CallbackQuery):
    data = cb.data or ""
    if data == "noop":
        await cb.answer()
        return

    if not is_admin(cb.from_user.id):
        await cb.answer(UZ["only_agent"], show_alert=False)
        return

    if not cb.inline_message_id:
        await cb.answer()
        return

    parts = data.split(":")

    if parts[0] == "lock":
        try:
            _, slug, units_s, months_s = parts
            units, months = int(units_s), int(months_s)
        except (ValueError, IndexError):
            await cb.answer("Invalid lock data")
            return
        calc = calculate(slug, units, months)
        try:
            await bot.edit_message_text(
                inline_message_id=cb.inline_message_id,
                text=format_quote(slug, calc, locked=True),
                parse_mode="HTML", reply_markup=None,
            )
        except TelegramBadRequest as e:
            log.warning(f"Lock edit failed: {e}")
        await cb.answer(UZ["locked_toast"])
        return

    try:
        cmd = parts[0]
        field = cmd[0]
        delta = int(cmd[1:])
        slug = parts[1]
        units = int(parts[2])
        months = int(parts[3])
    except (ValueError, IndexError):
        await cb.answer("Invalid action")
        return

    if slug not in PRODUCTS:
        await cb.answer("Unknown product")
        return
    p = PRODUCTS[slug]

    if field == "u":
        new_val = units + delta
        if new_val < p["min_units"]:
            await cb.answer(UZ["min_units_msg"].format(n=p["min_units"]))
            return
        if new_val > MAX_UNITS:
            await cb.answer(UZ["max_units_msg"].format(n=MAX_UNITS))
            return
        units = new_val
    elif field == "m":
        new_val = months + delta
        if new_val < p["min_months"]:
            await cb.answer(UZ["min_months_msg"].format(name=p["name"], n=p["min_months"]))
            return
        if new_val > MAX_MONTHS:
            await cb.answer(UZ["max_months_msg"].format(n=MAX_MONTHS))
            return
        months = new_val
    else:
        await cb.answer("Invalid field")
        return

    calc = calculate(slug, units, months)
    try:
        await bot.edit_message_text(
            inline_message_id=cb.inline_message_id,
            text=format_quote(slug, calc),
            parse_mode="HTML",
            reply_markup=make_keyboard(slug, calc["units"], calc["months"]),
        )
    except TelegramBadRequest as e:
        if "not modified" not in str(e).lower():
            log.warning(f"Edit failed: {e}")
    await cb.answer()


# ----- /start -----

@dp.message(CommandStart())
async def on_start(message: Message):
    uid = message.from_user.id
    name = message.from_user.first_name or "User"
    me = await bot.get_me()

    if not is_admin(uid):
        await message.answer(
            UZ["no_access_msg"].format(name=name, company=COMPANY_NAME, uid=uid),
            parse_mode="HTML",
        )
        return

    steps = "\n".join(s.format(username=me.username) for s in UZ["welcome_steps"])
    products_list = "\n".join(
        f"  • <b>{p['name']}</b> — {fmt_som(p['per_unit_fee'])} / "
        f"{'qurilma' if p['unit_label'] == 'device' else 'foydalanuvchi'} / {UZ['month']}"
        + (f"  (eng kamida {p['min_months']} {UZ['month']})" if p["min_months"] > 1 else "")
        for _, p in PRODUCTS.items()
    )
    owner_hint = ""
    if is_owner(uid):
        owner_hint = (
            "\n\n<b>Egasi buyruqlari:</b>\n"
            "  /admins — adminlar ro'yxati\n"
            "  /addadmin &lt;id&gt; [ism] — admin qo'shish\n"
            "  /removeadmin &lt;id&gt; — adminni olib tashlash"
        )
    await message.answer(
        f"{UZ['welcome_title']}, {name}!\n\n"
        f"<b>{UZ['welcome_intro']}</b>\n{steps}\n\n"
        f"<b>{UZ['products_header']}</b>\n{products_list}\n\n"
        f"<i>{UZ['tip'].format(username=me.username)}</i>"
        f"{owner_hint}",
        parse_mode="HTML",
    )


# ----- Admin management -----

@dp.message(Command("myid"))
async def cmd_myid(message: Message):
    await message.answer(UZ["myid_msg"].format(uid=message.from_user.id), parse_mode="HTML")


@dp.message(Command("admins"))
async def cmd_admins(message: Message):
    if not is_owner(message.from_user.id):
        await message.answer(UZ["owner_only"])
        return
    lines = [UZ["admin_list_header"], f"  • <b>Egasi</b> — <code>{OWNER_ID}</code>"]
    if admins:
        for i, (uid, name) in enumerate(sorted(admins.items()), start=1):
            lines.append(f"  {i}. {name} — <code>{uid}</code>")
    else:
        lines.append(f"\n<i>{UZ['admin_list_empty']}</i>")
    await message.answer("\n".join(lines), parse_mode="HTML")


@dp.message(Command("addadmin"))
async def cmd_addadmin(message: Message):
    if not is_owner(message.from_user.id):
        await message.answer(UZ["owner_only"])
        return
    args = (message.text or "").split(maxsplit=2)
    if len(args) < 2:
        await message.answer(UZ["usage_addadmin"], parse_mode="HTML")
        return
    try:
        new_id = int(args[1])
    except ValueError:
        await message.answer(UZ["invalid_id"])
        return
    new_name = args[2].strip() if len(args) > 2 else f"User {new_id}"
    if new_id == OWNER_ID:
        await message.answer("Egasi allaqachon bor.")
        return
    if new_id in admins:
        await message.answer(UZ["admin_already"].format(name=admins[new_id]))
        return
    admins[new_id] = new_name
    save_admins()
    await message.answer(
        UZ["admin_added"].format(name=new_name, uid=new_id, count=len(admins) + 1),
        parse_mode="HTML",
    )


@dp.message(Command("removeadmin"))
async def cmd_removeadmin(message: Message):
    if not is_owner(message.from_user.id):
        await message.answer(UZ["owner_only"])
        return
    args = (message.text or "").split()
    if len(args) < 2:
        await message.answer(UZ["usage_removeadmin"], parse_mode="HTML")
        return
    try:
        target_id = int(args[1])
    except ValueError:
        await message.answer(UZ["invalid_id"])
        return
    if target_id == OWNER_ID:
        await message.answer(UZ["cant_remove_owner"])
        return
    if target_id not in admins:
        await message.answer(UZ["admin_not_found"])
        return
    del admins[target_id]
    save_admins()
    await message.answer(UZ["admin_removed"].format(uid=target_id), parse_mode="HTML")


# ----- HTTP health endpoint (keeps Render free tier from sleeping) -----

async def health(request):
    return web.Response(text="OK — bot alive")


def make_web_app() -> web.Application:
    app = web.Application()
    app.router.add_get("/", health)
    app.router.add_get("/health", health)
    return app


# ----- Run -----

async def main():
    me = await bot.get_me()
    log.info(f"Bot started: @{me.username}")
    log.info(f"Owner: {OWNER_ID}")
    log.info(f"Admins loaded ({len(admins)}): {list(admins.keys())}")
    log.info(f"Products: {list(PRODUCTS.keys())}")

    # Start the tiny HTTP server (for uptime pings + Render's health check)
    runner = web.AppRunner(make_web_app())
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", HTTP_PORT)
    await site.start()
    log.info(f"Health endpoint listening on port {HTTP_PORT}")

    # Start the Telegram bot polling (this blocks forever)
    await dp.start_polling(bot)


if __name__ == "__main__":
    if not BOT_TOKEN or BOT_TOKEN == "PASTE_YOUR_TOKEN_HERE_FOR_LOCAL_DEV":
        print("ERROR: BOT_TOKEN is not set.")
        print("  Local dev: paste your token into BOT_TOKEN_FALLBACK in bot.py")
        print("  Production: set the BOT_TOKEN environment variable")
        raise SystemExit(1)
    if not OWNER_ID:
        print("ERROR: OWNER_ID is not set. Set the OWNER_ID environment variable or fix the fallback.")
        raise SystemExit(1)
    asyncio.run(main())