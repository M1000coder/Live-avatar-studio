# Live Avatar Studio 🎭

**One character. Any AI. Your live show in 3 clicks** — a free, local-first
studio to design an original avatar, write what it should do, let it talk with
chat, and send it to OBS / TikTok LIVE Studio. No account, no cloud required,
no voice cloning, no copyrighted assets.

![License: MIT](https://img.shields.io/badge/license-MIT-green)

![Live Avatar Studio — original avatar, moderated chat and show timeline](assets/hero.svg)

**Problem:** Going live with a character usually needs cloud tools, cloning or unsafe chat.
**Result:** An original local avatar with a show timeline, moderated chat and OBS overlay.
**Try it:** `python3 -m liveavatar.server` then open http://127.0.0.1:8765/

## What it does

- **Character modeller** — name, role, personality, catchphrase, topics,
  boundaries, language, hair/ears/accessory, colours, 2D / 2.5D / pseudo-3D
  style, voice pitch & speed. Or drop in your own PNG/WebP avatar (it stays in
  your browser). Export/import the character as JSON.
- **Direct the show** — write *"Welcome everyone; explain the topic; ask the
  chat a question; dance; thank everyone"* and the studio builds a timeline of
  lines, actions (wave, dance, think, celebrate, point, bow, sleep, surprise,
  heart) and expressions. Press **Play** and the character performs it with
  voice and lip-sync mouth animation.
- **Talk with chat** — built-in offline brain, optional local **Ollama**, or any
  **OpenAI-compatible** API. Browser text-to-speech voices, optional microphone
  speech recognition (explicit button, browser permission).
- **Moderation first** — links, personal data, spam offers, prompt injection,
  floods, repeats, banned words, slow mode and a raid shield are held/rejected
  *before* the character can answer. Human approval mode is on by default.
- **OBS-ready overlay** — transparent Browser Source at `/overlay`
  (1080×1920), green-screen at `/overlay?bg=green`, captions, AI-character
  disclosure badge, community goal bar, manual alerts, scenes.
- **Safety built in** — emergency mute + hide, AI disclosure toggle, localhost
  by default, secrets only via environment variables, no TikTok scraping,
  login automation, or eligibility bypass.

## Quick start (3 clicks)

```bash
python3 -m liveavatar.server
# open http://127.0.0.1:8765/
```

1. Design your character on the left.
2. Write what it should do, press **Build timeline**, then **Play**.
3. In OBS, add a **Browser Source** → `http://127.0.0.1:8765/overlay`,
   1080×1920. Start OBS Virtual Camera and pick it in TikTok LIVE Studio —
   or use a stream key **only if TikTok gives your account one**.

No dependencies: Python 3.10+ standard library only.

## Connect an AI brain (optional, free routes first)

| Brain | Cost | Setup |
|---|---|---|
| Built-in local brain | Free, offline | Default. Persona-aware replies. |
| Ollama (local models) | Free, offline | Install Ollama, pull a model, choose **Ollama**, endpoint `http://127.0.0.1:11434`, model name. |
| OpenAI-compatible API | Depends on provider | Choose the provider, set endpoint + model, put the key in the `LIVE_AVATAR_AI_KEY` environment variable (never in the page). Remote endpoints need `LIVE_AVATAR_ALLOW_REMOTE_AI=1` and HTTPS. |

Voices: your browser/OS voices by default. For local neural TTS, see
`docs/TOOLS_MAP.md` (Kokoro Apache-2.0; Piper GPL engine + per-voice licences —
check each voice). **Never clone a real person's voice without consent.**

## TikTok LIVE, honestly

- Eligibility (age, followers, region, good standing) is decided by TikTok and
  changes; check your own account. This tool cannot and will not bypass it.
- Legit routes: **TikTok LIVE Studio** (camera / window capture),
  **OBS Virtual Camera** into LIVE Studio, or **OBS + server URL/stream key**
  if TikTok provides them to your account. Never share a stream key.
- Chat enters via the simulator, a chat file import, or your own local webhook
  (`POST /api/chat`). There is no TikTok chat scraping or auto-posting.
- Keep the **AI character** disclosure on. Follow TikTok Community Guidelines,
  music copyright rules, and local law.

## Configuration

| Variable | Meaning |
|---|---|
| `LIVE_AVATAR_HOST` / `LIVE_AVATAR_PORT` | Bind address (default `127.0.0.1:8765`) |
| `LIVE_AVATAR_TOKEN` | Required for non-local bind; send as `X-Live-Avatar-Token` |
| `LIVE_AVATAR_AI_KEY` | API key for OpenAI-compatible brain (env only) |
| `LIVE_AVATAR_ALLOW_REMOTE_AI=1` | Allow HTTPS remote AI endpoints |

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Docs

- `START_HERE.md` — beginner-proof, step by step
- `INSTALL_BY_AI.md` — use it with Claude / ChatGPT / Gemini / Muse / Ollama…
- `docs/OBS_TIKTOK.md` — OBS + TikTok LIVE routes, vertical settings
- `docs/SAFETY.md` — moderation, disclosure, privacy, emergency controls
- `docs/TOOLS_MAP.md` — free tools & licences (avatar, voice, moderation)

## Licence

MIT. The included avatar is original parametric SVG art. Your own images,
models, voices and music keep their own licences — verify before streaming.
