# TechPulse: auto-updating dashboard (Hinglish setup)

Ye project roz subah (7:00 AM IST) feeds se top **30 updates** uthata hai aur
tumhara dashboard (GitHub Pages par) apne aap update kar deta hai. Telegram ki zaroorat nahi.

## Setup (10 minute, free)
1. GitHub par ek **public** repo banao (GitHub Pages free plan par public repo se milta hai).
   Is folder ki saari files upload karo, `.github/workflows/` ke saath.
2. Repo: **Settings → Pages → Build and deployment → Source: GitHub Actions**.
3. **Actions → Daily Dashboard → Run workflow.** 2-3 minute baad run ke "deploy" step
   mein dashboard ka URL dikhega (aur Settings → Pages mein bhi).
4. Optional: **Settings → Secrets and variables → Actions → New secret** `ANTHROPIC_API_KEY`
   (paid API) daalo to har update ke saath Hinglish "Why it matters" aur "Video angle" bhi aayega.

## Seedhi baat
- **Dashboard public URL par hoga**, link jisko pata ho wo dekh sakta hai. Isme sirf public news links aur
  short snippets hote hain.
- Maine pipeline nakli feeds par test ki hai. **Real feeds, GitHub Actions/Pages deploy aur Anthropic API
  maine yahan se nahi chalaye.** `feeds.txt` ke URLs live test nahi hue; jo fail hongi, workflow log mein
  `[warn] fail:` mein dikhengi. Pehle run ke baad log dekh lena.
- **Roz 30 updates guaranteed nahi hain.** Itni items tabhi milengi jab feeds mein last 36 ghante mein
  itni relevant posts hon. Kam mile to `feeds.txt` mein feeds jodo ya `alert.py` ke `KEYWORDS` badhao.
- Auto-collected items par curated “Verify” notes nahi hote. Dashboard har item ke saath original source ka
  link deta hai; claims bolne se pehle wahi kholo. Hinglish notes AI-generated hote hain aur sirf title/snippet par bante hain.
- History `data/items.json` mein 14 din (`KEEP_DAYS`) tak jama hoti hai, repo mein commit hokar.
- GitHub schedule kabhi kuch minute late ho sakta hai; public repo mein 60 din activity na ho to schedule band ho sakta hai.
- Action versions (`checkout@v4`, `deploy-pages@v4` waghera) purane lage to GitHub ke warning ke hisaab se update karo.

## Customize
`feeds.txt` (sources), `alert.py` ke `KEYWORDS` (scoring), workflow mein `TOP_N`, `LOOKBACK_HOURS`.
Local test: `python build_dashboard.py` phir `docs/index.html` browser mein kholo.
"# Techpulse-Daily-Ai-Update-Dashboard" 
