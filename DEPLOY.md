# Deploying Jarvis Bot to Render (free, 24/7)

This guide takes you from "bot runs on my laptop" to "bot runs in the cloud, even when my laptop is off." Free forever, no credit card required.

**Total time:** about 45 minutes the first time.

**What you'll create accounts for:** GitHub (free), Render (free), UptimeRobot (free). Three accounts, three passwords — write them down somewhere safe.

---

## Before you start: the new bot.py

Before deploying, replace your local `bot.py` and `requirements.txt` with the new versions from this folder. The bot still runs the same way locally, but now it can also read its token from environment variables (essential for cloud deployment), and it has a small HTTP endpoint that keeps the cloud server awake.

Test it locally first:
1. Replace `bot.py` and `requirements.txt`
2. Open `bot.py`, paste your token into `BOT_TOKEN_FALLBACK` (just for local testing)
3. `python -m pip install -r requirements.txt`  ← installs new aiohttp dependency
4. `python bot.py`
5. Verify the bot still works in Telegram as before

If local works, you're ready to deploy.

---

## Part 1 — Install Git and create a GitHub account (10 min)

Git is a tool that uploads your code to GitHub. GitHub is where Render reads your code from.

### Install Git (Windows)
1. Go to https://git-scm.com/download/win
2. Download and run the installer
3. Accept all the default options (just keep clicking "Next")
4. Verify in a NEW terminal: `git --version` should print something like `git version 2.43.0`

### Create a GitHub account
1. Go to https://github.com/signup
2. Sign up with your email — pick any username, e.g. `jarvis-uz`
3. Verify your email when GitHub sends a code

### Tell Git who you are
In VS Code's terminal (in your `jarvis-bot` folder), run these two commands, replacing the example with your info:

```
git config --global user.name "Your Name"
git config --global user.email "your@email.com"
```

Same email you used to sign up for GitHub.

---

## Part 2 — Push your bot to GitHub (10 min)

### Create the repository on GitHub
1. Go to https://github.com/new
2. **Repository name:** `jarvis-bot`
3. **Privacy:** select **Private** (very important — even though the token is now in env vars, keep it private out of habit)
4. **Don't** initialize with README/gitignore/license (we already have a .gitignore)
5. Click **Create repository**
6. On the next page, copy the URL near the top — looks like `https://github.com/your-username/jarvis-bot.git`

### Push your code

In VS Code's terminal, in your `jarvis-bot` folder, run these one at a time:

```
git init
git add .
git commit -m "Initial bot"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/jarvis-bot.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your actual GitHub username.

The last command will ask for your credentials:
- **Username:** your GitHub username
- **Password:** NOT your GitHub password. GitHub doesn't accept passwords anymore. You need a **Personal Access Token**:
  1. Open https://github.com/settings/tokens/new
  2. **Note:** type "jarvis-bot push"
  3. **Expiration:** 90 days (or no expiration if you don't mind)
  4. **Scopes:** tick the box next to `repo` (the whole top section)
  5. Scroll down, click **Generate token**
  6. **COPY THE TOKEN NOW** — you won't see it again. Paste it as the password when Git asks.

After `git push` succeeds, refresh your GitHub repo page — you should see your three files there (`bot.py`, `requirements.txt`, `.gitignore`, etc).

**Important — never push your token!** Open `bot.py` once more, change `BOT_TOKEN_FALLBACK` back to `"PASTE_YOUR_TOKEN_HERE_FOR_LOCAL_DEV"`, save it, then:

```
git add bot.py
git commit -m "Clear token"
git push
```

Now your code is on GitHub without secrets. The real token will live as a Render environment variable in the next step.

---

## Part 3 — Deploy on Render (10 min)

### Create a Render account
1. Go to https://render.com
2. Click **Get Started** → **Sign up with GitHub** (easiest — it auto-connects your repos)
3. Authorize Render to read your GitHub

### Create the Web Service
1. On the Render dashboard, click **New +** (top right) → **Web Service**
2. Find `jarvis-bot` in your repository list, click **Connect**
3. Fill in the form:

   | Field | Value |
   |---|---|
   | **Name** | `jarvis-bot` (or anything you like — becomes part of your URL) |
   | **Region** | Frankfurt (closest to Uzbekistan) |
   | **Branch** | `main` |
   | **Runtime** | Python 3 (auto-detected) |
   | **Build Command** | `pip install -r requirements.txt` |
   | **Start Command** | `python bot.py` |
   | **Instance Type** | **Free** ← scroll down, must select this |

4. **Before clicking Create**, scroll down to **Environment Variables** and click **Add Environment Variable** for each:

   | Key | Value |
   |---|---|
   | `BOT_TOKEN` | your real token from @BotFather |
   | `OWNER_ID` | your Telegram user ID (just numbers) |
   | `PYTHON_VERSION` | `3.11.9` |

5. Click **Create Web Service**

Render starts building. Watch the **Logs** tab. It takes 2-5 minutes. When you see:
```
Bot started: @your_bot_username
Health endpoint listening on port 10000
```
…the bot is live in the cloud. 🎉

Note your service URL at the top of the page — looks like `https://jarvis-bot-xyz.onrender.com`. You'll need it for Part 4.

### Test it
1. Open Telegram on your phone
2. In any chat, type `@your_bot_username amocrm 5 6`
3. The product card should appear with the quote
4. **Optional sanity test:** close your laptop, wait 5 minutes, try again from your phone. If it still works → cloud deployment confirmed.

---

## Part 4 — Keep the bot awake with UptimeRobot (10 min)

Render's free tier puts services to sleep after 15 minutes of no incoming HTTP traffic. Your bot makes outgoing connections to Telegram, which doesn't count. Solution: have a free service ping your bot's URL every 5 minutes, which counts as "traffic" and keeps it awake.

### Create UptimeRobot account
1. Go to https://uptimerobot.com
2. Sign up (free tier allows 50 monitors, you'll use 1)
3. Verify your email

### Create the monitor
1. Click **+ New Monitor**
2. Fill in:

   | Field | Value |
   |---|---|
   | **Monitor Type** | HTTP(s) |
   | **Friendly Name** | jarvis bot ping |
   | **URL** | `https://jarvis-bot-xyz.onrender.com/health` (your Render URL + `/health`) |
   | **Monitoring Interval** | 5 minutes |

3. Click **Create Monitor**

UptimeRobot will now hit your bot's `/health` endpoint every 5 minutes, which keeps Render from sleeping. You'll also get an email if your bot ever goes down.

---

## You're done

Your bot now:
- Runs 24/7 in the cloud (Frankfurt server)
- Costs $0/month
- Auto-restarts if it crashes
- Sends you email alerts if it goes offline
- Doesn't need your laptop running

---

## Updating the bot later

Whenever you change pricing, products, or anything in `bot.py`:

1. Edit the file locally in VS Code
2. In the terminal:
   ```
   git add .
   git commit -m "describe what changed"
   git push
   ```
3. Render detects the push and redeploys automatically (takes ~2 minutes)
4. Watch the deploy in the Render dashboard logs

---

## About admins on Render free tier

There's one caveat: Render free tier doesn't have permanent disk storage. The `admins.json` file you create with `/addadmin` will be **lost** when:
- You push new code to GitHub (triggers redeploy)
- Render does occasional maintenance (rare, maybe weekly)

**Solution:** also set an environment variable for "permanent" admins.

In Render dashboard → your service → **Environment** tab → **Add Environment Variable**:

| Key | Value (example) |
|---|---|
| `INITIAL_ADMINS` | `456789012:Akmal,789012345:Dilnoza,234567890:Bekzod` |

Format: `id:name` pairs separated by commas. These get re-loaded automatically every time the service starts, so even after a restart your team has access.

For occasional one-off additions (someone trying the bot once), `/addadmin` is fine — they'll just need to be re-added if Render restarts. For real team members, put them in `INITIAL_ADMINS`.

---

## Troubleshooting

**Build fails with "ERROR: Could not find a version that satisfies the requirement..."**
Check `requirements.txt` is exactly:
```
aiogram>=3.13,<4.0
aiohttp>=3.9,<4.0
```

**Bot logs show "Bot started" but it doesn't respond in Telegram**
- The token in `BOT_TOKEN` env var is wrong, or
- You forgot to enable inline mode in BotFather (`/mybots` → your bot → Bot Settings → Inline Mode → Turn On)

**`git push` fails with "Permission denied"**
Your Personal Access Token expired or was typed wrong. Generate a new one (Part 2) and try again.

**Service keeps spinning down despite UptimeRobot**
Check the URL in UptimeRobot — it must include `/health` at the end. Also check that UptimeRobot says "UP" in its dashboard.

**"My free hours are running out!"**
Render gives 750 free instance-hours per month, which is enough for one service running 24/7 (744 hours in a 31-day month). You're fine with one service. Don't deploy a second one on the same free account.

**I want my bot to respond instantly even after long inactivity**
The cold-start delay only happens if UptimeRobot stops pinging or your service crashed. With UptimeRobot pinging every 5 minutes, the bot is effectively always warm. If you still see delays, check UptimeRobot's monitor logs.

**Help, I lost my Render URL**
Render dashboard → your service → URL is at the top of the page.

---

## When to upgrade past free

Free tier handles your use case for a long time. Consider paid ($7-25/month on Render) only if:
- You start sending 1000+ quotes per day (unlikely for a small business)
- You need point-in-time persistence guarantees for compliance reasons
- You want geographic redundancy (multi-region)

For Jarvis at small-business scale, Render free + UptimeRobot is probably good for the next 2-3 years.
