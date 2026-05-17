# Jarvis Pricing Bot — Setup Guide

This bot lets you type something like `@your_bot_name amocrm 5 6` in any Telegram chat and instantly send a formatted price quote to your client.

You only need to do this setup once. Plan for about 20 minutes the first time.

---

## What you'll do

1. Install Python (5 min, one time)
2. Create your bot in Telegram with @BotFather (3 min)
3. Get your own Telegram ID from @userinfobot (1 min)
4. Open the project in VS Code and edit one section of `bot.py` (3 min)
5. Run the bot (1 min)
6. Test it (1 min)

---

## Step 1 — Install Python

### Windows

1. Go to https://www.python.org/downloads/
2. Click the big yellow "Download Python 3.x" button
3. Open the installer
4. **IMPORTANT**: on the first installer screen, tick the checkbox at the bottom that says **"Add python.exe to PATH"**. This is easy to miss and skipping it causes most setup problems.
5. Click "Install Now" and wait for it to finish

To check it worked: press `Win + R`, type `cmd`, press Enter. In the black window, type `python --version` and press Enter. You should see something like `Python 3.12.4`. If yes, you're good.

### Mac

1. Go to https://www.python.org/downloads/macos/
2. Download and run the installer for the latest Python 3
3. Open Terminal and type `python3 --version` to verify

---

## Step 2 — Create your bot in Telegram

1. In Telegram, search for **@BotFather** (the one with the blue checkmark) and open the chat
2. Send: `/newbot`
3. BotFather asks for a name. Type something human-readable, like: `Jarvis Pricing`
4. Then it asks for a username. This must end in `bot` and be unique on Telegram. Try: `jarvis_pricing_bot`. If taken, try variations like `jarvis_price_uz_bot`.
5. BotFather will reply with a long token that looks like:
   ```
   7891234567:AAH5KqLMnopQrsTuvWxyz123abc-DEFghij
   ```
   **Copy this token.** You'll paste it into the code in Step 4.

6. Still in BotFather, enable inline mode:
   - Send `/mybots`
   - Tap your new bot
   - Tap **Bot Settings** → **Inline Mode** → **Turn on**
   - Tap **Edit inline placeholder** and type: `product users months`
   - Then go back twice to return to the bot menu

That's it for BotFather. Don't close it yet though — keep the token handy.

---

## Step 3 — Get your Telegram user ID

The bot needs to know which Telegram accounts are allowed to use it. Telegram identifies users by a numeric ID, not by username, so you need yours.

1. In Telegram, search for **@userinfobot** and open the chat
2. Send any message (e.g. just `hi`)
3. It replies with your info. **Copy the number next to "Id"** — it's something like `123456789`.

---

## Step 4 — Set up the code

1. Create a folder on your Desktop called `jarvis-bot`
2. Put these three files into it:
   - `bot.py`
   - `requirements.txt`
   - `README.md` (this file)
3. Open VS Code
4. Go to **File → Open Folder** and select your `jarvis-bot` folder
5. Open the terminal in VS Code: **View → Terminal** (or press `` Ctrl + ` ``)
6. In the terminal, type this and press Enter:
   ```
   python -m pip install -r requirements.txt
   ```
   This downloads the Telegram library. It takes about 30 seconds. You'll see lines scrolling by — that's normal. Wait until you get your prompt back.

7. In VS Code's left sidebar, click `bot.py` to open it
8. Find the section near the top marked:
   ```
   # CONFIGURATION   <-- EDIT THIS SECTION
   ```
9. Edit these four things:

   **a)** Replace `PASTE_YOUR_BOT_TOKEN_HERE` with your token from Step 2:
   ```python
   BOT_TOKEN = "7891234567:AAH5KqLMnopQrsTuvWxyz123abc-DEFghij"
   ```
   Keep the quotes around it.

   **b)** Replace `123456789` in the ADMINS list with your Telegram ID from Step 3:
   ```python
   ADMINS = [
       456789012,  # me
   ]
   ```
   No quotes around the number. Keep the comma at the end.

   **c)** Set your contact username:
   ```python
   CONTACT = "@your_actual_telegram_handle"
   ```

   **d)** (Optional) Adjust the products — change prices, add a new one, etc. The format is repeated, so copy a block and edit it if you want to add something.

10. Save the file: `Ctrl + S` (or `Cmd + S` on Mac)

---

## Step 5 — Run the bot

In the same terminal, type:

```
python bot.py
```

You should see output like:

```
2026-05-16 10:24:01  INFO  Bot started: @jarvis_pricing_bot
2026-05-16 10:24:01  INFO  Admins: [456789012]
2026-05-16 10:24:01  INFO  Products: ['moizvonki', 'onlinepbx', 'amocrm']
```

The bot is now running. **Keep this terminal window open** — closing it (or closing VS Code, or shutting your laptop) stops the bot.

To stop the bot later: in the terminal, press `Ctrl + C`.

---

## Step 6 — Test it

1. In Telegram, search for your bot's username (whatever you chose in Step 2)
2. Open the chat and send `/start` — the bot should welcome you and list your products. If it does, the basics are working.
3. Now go to any other chat — your Saved Messages is good for testing — and at the bottom, in the message input, type:
   ```
   @jarvis_pricing_bot amocrm 5 6
   ```
   (Use your actual bot username, of course.)
4. After a moment, a preview should appear above the keyboard showing `amoCRM · 5 user × 6 mo` and the calculated total.
5. Tap the preview. The formatted quote message gets sent into the chat. 🎉

If it doesn't work, see Troubleshooting below.

---

## Daily use

### Sending a quote in a client chat

In any chat with a client, type your bot's username plus the product and numbers:

| Type this                               | What happens                                       |
|-----------------------------------------|----------------------------------------------------|
| `@jarvis_pricing_bot amocrm 5 6`        | Quote: amoCRM, 5 users, 6 months                   |
| `@jarvis_pricing_bot moizvonki 3 3`     | Quote: Moizvonki, 3 devices, 3 months              |
| `@jarvis_pricing_bot onlinepbx 10 12`   | Quote: OnlinePBX, 10 users, 12 months              |
| `@jarvis_pricing_bot amocrm`            | Default amoCRM quote with minimum settings         |
| `@jarvis_pricing_bot`                   | List of all your products                          |

The bot also shows you alternates with 12 and 24 months, so if a client is hesitant, you can quickly suggest a longer commitment with the bigger total visible.

### Changing prices

1. In the terminal, press `Ctrl + C` to stop the bot
2. Open `bot.py` in VS Code
3. Find the product in the `PRODUCTS` section
4. Change the number — e.g. `"per_unit_fee": 169_000` → `"per_unit_fee": 189_000`
   (The underscore in `189_000` is just for readability — Python treats it the same as `189000`.)
5. Save the file (`Ctrl + S`)
6. Restart: `python bot.py`

### Adding a new product

In the `PRODUCTS` section, copy one of the existing entries and edit it. For example, after the `amocrm` block:

```python
"bitrix24": {
    "name": "Bitrix24",
    "unit_label": "user",
    "base_fee": 0,
    "per_unit_fee": 220_000,
    "min_units": 1,
    "min_months": 3,
},
```

The key on the first line (`"bitrix24"`) is what you'll type in the inline command: `@your_bot bitrix24 5 6`. Use only lowercase letters and no spaces.

Save, restart the bot, done.

### Adding a teammate

Get their Telegram ID (have them message @userinfobot themselves), then add a line to `ADMINS`:

```python
ADMINS = [
    456789012,  # me
    789012345,  # Akmal
    234567890,  # Dilnoza
]
```

Save, restart, they can now use the bot.

---

## Making the bot run 24/7

Right now the bot only works when your laptop is on and the terminal is running. That's fine for testing but not for real day-to-day use — you wanted this exactly so you don't need your laptop.

When you've used the local version for a few days and confirmed it saves you time, the next step is to put it on a tiny cloud server. The simplest options:

1. **Railway.app** — easiest. Push code, click deploy. About $5/month after the free trial.
2. **Render.com** — similar, has a free tier with sleep-after-inactivity (annoying for bots).
3. **Cheap VPS** like Hetzner or Vultr — $4–5/month, runs forever, more setup.

When you're ready for this step, message me and I'll write you a deployment guide for whichever you pick.

---

## Troubleshooting

**`'python' is not recognized as an internal or external command`**
Python wasn't added to PATH during install. Reinstall Python and tick the "Add to PATH" checkbox.

**`No module named aiogram`**
You skipped `python -m pip install -r requirements.txt`. Run it.

**Bot replies "Access denied" when I use it inline**
Your Telegram ID isn't in the `ADMINS` list, or you wrote it as `"456789012"` (with quotes) instead of `456789012` (no quotes — it must be a number). The bot's denied message shows your actual ID, so you can compare it against what you put in the code.

**The inline preview never appears**
Most likely you didn't enable inline mode in BotFather (Step 2, point 6). Go back and check. Also try forcing Telegram to refresh: type your bot name, wait a few seconds, delete it, type again.

**Bot crashes immediately with an error about the token**
The token is wrong — most likely a missing quote, an extra space, or a character lost in copy-paste. Double-check the token string in `bot.py`.

**The quote message looks broken or has weird `<b>` tags showing**
Your `CONTACT` value probably has a `<` or `>` character. Use simple text like `@your_username`.

**I want to stop the bot**
In the terminal where it's running, press `Ctrl + C`.

---

## Files in this folder

- **`bot.py`** — the bot's brain. The CONFIGURATION section at the top is the only part you'll normally touch.
- **`requirements.txt`** — lists the one Python library the bot uses (aiogram). Don't edit.
- **`README.md`** — this file.
