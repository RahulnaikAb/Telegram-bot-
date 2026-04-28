# 👕 Telegram AI Clothes Changer Bot

Virtual try-on Telegram bot — powered by IDM-VTON (free HuggingFace Space).

## How It Works

1. User sends their full-body photo
2. User sends a garment/clothes photo
3. AI (IDM-VTON) puts the garment on the person
4. Bot sends back the result image

No GPU needed on your end — all AI runs on HuggingFace's free servers!

---

## 🚀 Setup Guide

### Step 1 — Create Telegram Bot

1. Open Telegram → search `@BotFather`
2. Send `/newbot`
3. Choose a name (e.g. `My Clothes Bot`)
4. Choose a username (e.g. `myclotheschangerbot`)
5. Copy the **API Token** you receive

### Step 2 — Local Setup (Test first)

```bash
# Clone / download this project
cd telegram-clothes-bot

# Create virtual environment
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env and paste your BOT_TOKEN

# Run the bot
python bot.py
```

Open Telegram → find your bot → send `/tryon` to test!

---

## 🌐 Free Hosting on Railway

Railway gives **$5 free credit/month** — enough to run a bot 24/7.

### Steps:

1. **Push code to GitHub:**
   ```bash
   git init
   git add .
   git commit -m "Initial bot"
   git remote add origin https://github.com/YOUR_USERNAME/clothes-bot.git
   git push -u origin main
   ```

2. **Deploy on Railway:**
   - Go to [railway.app](https://railway.app)
   - Sign up with GitHub
   - Click **"New Project" → "Deploy from GitHub repo"**
   - Select your repo

3. **Set Environment Variables on Railway:**
   - Go to your project → **Variables** tab
   - Add: `BOT_TOKEN` = your token from BotFather
   - Add: `HF_SPACE` = `yisol/IDM-VTON`

4. Railway will auto-detect the `Procfile` and deploy. Done! 🎉

---

## 🌐 Alternative: Free Hosting on Render

1. Go to [render.com](https://render.com) → Sign up
2. New → **Background Worker**
3. Connect your GitHub repo
4. Set:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python bot.py`
5. Add environment variables (`BOT_TOKEN`, `HF_SPACE`)
6. Deploy!

---

## 📱 Bot Commands

| Command | Description |
|---------|-------------|
| `/start` | Welcome message |
| `/tryon` | Start virtual try-on session |
| `/help` | Show help |
| `/cancel` | Cancel current session |

---

## 💡 Tips for Best Results

- **Person photo:** Full body, front-facing, plain background, good lighting
- **Garment photo:** Single item on white/light background (like product photos)
- Processing takes ~30–60 seconds (free HF Spaces can queue)

---

## 🔧 Troubleshooting

**Bot not responding?**
- Check your `BOT_TOKEN` is correct
- Make sure Railway/Render worker is running

**AI taking too long?**
- HF Spaces have a queue — peak hours mein thoda time lagta hai
- Try again in a few minutes

**Error from HF Space?**
- The Space might be sleeping (cold start). Try again after 30s.
- Or switch `HF_SPACE` to `levihsu/OOTDiffusion` in .env

---

## 🆓 Free Tier Summary

| Service | Free Limit | Used For |
|---------|------------|----------|
| Telegram Bot API | Unlimited | Bot messaging |
| HuggingFace Spaces | Unlimited (queued) | IDM-VTON AI |
| Railway | $5/month credit | Bot hosting |

**Total cost: $0** (within Railway free tier)
