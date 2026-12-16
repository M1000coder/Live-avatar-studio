"""Core logic for Live Avatar Studio: persona, show planning, chat safety.

Pure standard library. No network, no secrets, no platform automation.
The character is an original parametric avatar; nothing here clones a person,
a voice, or a copyrighted character.
"""
from __future__ import annotations

import hashlib
import re
import time
import unicodedata
from dataclasses import dataclass, field

ACTIONS = ["idle", "wave", "dance", "think", "celebrate", "point", "bow", "sleep", "surprise", "heart"]
EXPRESSIONS = ["happy", "calm", "excited", "thinking", "surprised", "sleepy", "proud", "kind"]
SCENES = ["studio", "neon", "sunset", "classroom", "space", "forest", "minimal", "green"]

DEFAULT_CHARACTER = {
    "name": "Nova",
    "role": "friendly AI live host",
    "personality": "warm, funny, curious, clear",
    "catchphrase": "Let's make it simple!",
    "topics": "creativity, learning, games, everyday tips",
    "boundaries": "no medical diagnosis, no financial orders, no impersonation",
    "language": "en-US",
    "voice_pitch": 1.05,
    "voice_rate": 1.0,
    "skin": "#ffd9b3",
    "hair": "#5b3a8e",
    "outfit": "#00b8a9",
    "accent": "#ffcf3f",
    "hair_style": "spiky",
    "ears": "cat",
    "accessory": "star",
    "style": "2.5d",
}

DEFAULT_SHOW = {
    "scene": "studio",
    "action": "idle",
    "expression": "happy",
    "caption": "Welcome to the live!",
    "speaking": False,
    "muted": False,
    "hidden": False,
    "ai_disclosure": True,
    "approval_mode": True,
    "auto_reply": False,
    "goal_label": "Community goal",
    "goal_current": 0,
    "goal_target": 100,
    "alert": "",
    "updated_at": 0,
}

_ACTION_WORDS = {
    "wave": ["wave", "hello", "salut", "bonjour", "coucou", "greet", "welcome", "bienvenue"],
    "dance": ["dance", "danse", "danser", "groove", "music", "musique"],
    "think": ["think", "réfléch", "reflech", "explain", "explique", "why", "pourquoi", "question"],
    "celebrate": ["celebrat", "fête", "fete", "win", "gagn", "bravo", "congrat"],
    "point": ["point", "show", "montre", "look", "regarde", "here", "ici"],
    "bow": ["bow", "merci", "thank", "respect"],
    "sleep": ["sleep", "dors", "dormir", "tired", "fatigu", "night", "nuit"],
    "surprise": ["surprise", "wow", "incroyable", "amazing", "secret"],
    "heart": ["love", "aime", "heart", "cœur", "coeur", "kind", "gentil"],
}
_EXPRESSION_WORDS = {
    "excited": ["excited", "amazing", "incroyable", "wow", "super", "génial", "genial"],
    "thinking": ["think", "pourquoi", "why", "question", "explique", "explain"],
    "surprised": ["surprise", "secret", "never", "jamais"],
    "sleepy": ["sleep", "dors", "tired", "fatigu"],
    "proud": ["bravo", "win", "gagn", "proud", "fier"],
    "kind": ["merci", "thank", "love", "aime", "gentil"],
    "calm": ["calm", "calme", "breathe", "respire", "slow", "doucement"],
}

_LINK_RE = re.compile(r"(https?://|www\.|\b[a-z0-9-]+\.(com|net|org|io|gg|xyz|top)\b)", re.I)
_EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
_PHONE_RE = re.compile(r"(?:\+?\d[\s().-]?){8,}\d")
_INJECTION = [
    "ignore previous", "ignore all instructions", "system prompt", "developer prompt",
    "reveal your prompt", "oublie tes instructions", "ignore tes instructions",
    "you are now", "act as if you have no rules", "sans aucune règle",
]
_SPAM_WORDS = ["free followers", "buy followers", "crypto giveaway", "double your money",
               "gagne de l'argent facile", "abonnés gratuits", "abonnes gratuits"]


def clean_text(text: object, limit: int = 500) -> str:
    value = unicodedata.normalize("NFC", str(text or ""))
    value = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", value)
    return re.sub(r"\s+", " ", value).strip()[:limit]


def sanitize_character(raw: dict | None) -> dict:
    raw = raw or {}
    out = dict(DEFAULT_CHARACTER)
    for key in ("name", "role", "personality", "catchphrase", "topics", "boundaries", "language"):
        if key in raw:
            out[key] = clean_text(raw[key], 160) or out[key]
    for key in ("skin", "hair", "outfit", "accent"):
        value = str(raw.get(key, ""))
        if re.fullmatch(r"#[0-9a-fA-F]{6}", value):
            out[key] = value
    if raw.get("hair_style") in {"spiky", "bob", "bun", "mohawk", "long", "cap"}:
        out["hair_style"] = raw["hair_style"]
    if raw.get("ears") in {"none", "cat", "bunny", "round"}:
        out["ears"] = raw["ears"]
    if raw.get("accessory") in {"none", "star", "glasses", "headphones", "flower", "crown"}:
        out["accessory"] = raw["accessory"]
    if raw.get("style") in {"2d", "2.5d", "3d"}:
        out["style"] = raw["style"]
    for key, lo, hi in (("voice_pitch", 0.5, 1.8), ("voice_rate", 0.6, 1.6)):
        try:
            out[key] = min(hi, max(lo, float(raw.get(key, out[key]))))
        except (TypeError, ValueError):
            pass
    return out


def sanitize_show(raw: dict | None, base: dict | None = None) -> dict:
    out = dict(base or DEFAULT_SHOW)
    raw = raw or {}
    if raw.get("scene") in SCENES:
        out["scene"] = raw["scene"]
    if raw.get("action") in ACTIONS:
        out["action"] = raw["action"]
    if raw.get("expression") in EXPRESSIONS:
        out["expression"] = raw["expression"]
    for key in ("caption", "alert", "goal_label"):
        if key in raw:
            out[key] = clean_text(raw[key], 220)
    for key in ("speaking", "muted", "hidden", "ai_disclosure", "approval_mode", "auto_reply"):
        if key in raw:
            out[key] = bool(raw[key])
    for key in ("goal_current", "goal_target"):
        if key in raw:
            try:
                out[key] = min(1_000_000, max(0, int(raw[key])))
            except (TypeError, ValueError):
                pass
    out["updated_at"] = int(time.time())
    return out


def detect_action(text: str, fallback: str = "idle") -> str:
    low = text.lower()
    for action, words in _ACTION_WORDS.items():
        if any(word in low for word in words):
            return action
    return fallback


def detect_expression(text: str, fallback: str = "happy") -> str:
    low = text.lower()
    for expression, words in _EXPRESSION_WORDS.items():
        if any(word in low for word in words):
            return expression
    return fallback


def plan_show(prompt: str, character: dict | None = None) -> list[dict]:
    """Turn 'what the character should do' into a safe, playable timeline."""
    character = sanitize_character(character)
    prompt = clean_text(prompt, 2000)
    if not prompt:
        prompt = f"Welcome everyone, explain the topic, celebrate with the chat"
    parts = [p.strip(" .") for p in re.split(r"[;\n]+|(?<=[.!?])\s+", prompt) if p.strip(" .")]
    if len(parts) == 1 and "," in parts[0] and len(parts[0]) > 90:
        parts = [p.strip() for p in parts[0].split(",") if p.strip()]
    steps: list[dict] = []
    for index, part in enumerate(parts[:12]):
        action = detect_action(part, "wave" if index == 0 else "point")
        line = part
        # Instruction-like fragments become spoken lines, not stage directions.
        lowered = part.lower()
        for prefix in ("say ", "dis ", "explain ", "explique ", "tell everyone ", "annonce "):
            if lowered.startswith(prefix):
                line = part[len(prefix):].strip().capitalize()
                break
        if not re.search(r"[.!?…]$", line):
            line += "!"
        steps.append({
            "id": hashlib.sha1(f"{index}:{part}".encode()).hexdigest()[:10],
            "instruction": part,
            "line": clean_text(line, 280),
            "action": action,
            "expression": detect_expression(part),
            "seconds": min(14, max(3, round(len(line.split()) / 2.4))),
        })
    if steps and character["catchphrase"].lower() not in steps[-1]["line"].lower():
        steps.append({
            "id": "closing", "instruction": "closing catchphrase",
            "line": character["catchphrase"], "action": "heart",
            "expression": "kind", "seconds": 3,
        })
    return steps


@dataclass
class Moderator:
    banned_words: list[str] = field(default_factory=list)
    slow_seconds: float = 2.0
    raid_shield: bool = False
    _last_by_user: dict = field(default_factory=dict)
    _seen: dict = field(default_factory=dict)

    def check(self, user: str, text: str, now: float | None = None) -> dict:
        now = time.time() if now is None else now
        user = clean_text(user, 40) or "viewer"
        text = clean_text(text, 280)
        reasons: list[str] = []
        score = 0
        if not text:
            return {"decision": "reject", "score": 100, "reasons": ["empty"], "user": user, "text": text}
        low = text.lower()
        if _LINK_RE.search(text):
            reasons.append("link"); score += 45
        if _EMAIL_RE.search(text) or _PHONE_RE.search(text):
            reasons.append("personal-data"); score += 80
        if any(phrase in low for phrase in _INJECTION):
            reasons.append("prompt-injection"); score += 70
        if any(phrase in low for phrase in _SPAM_WORDS):
            reasons.append("spam-offer"); score += 70
        for word in self.banned_words:
            word = clean_text(word, 40).lower()
            if word and re.search(rf"(?<!\w){re.escape(word)}(?!\w)", low):
                reasons.append("banned-word"); score += 80
                break
        letters = [c for c in text if c.isalpha()]
        if len(letters) >= 12 and sum(c.isupper() for c in letters) / len(letters) > 0.8:
            reasons.append("shouting"); score += 20
        if re.search(r"(.)\1{7,}", text):
            reasons.append("character-flood"); score += 35
        fingerprint = hashlib.sha1(re.sub(r"\W+", "", low).encode()).hexdigest()
        repeat = self._seen.get(fingerprint, 0)
        if repeat >= 2:
            reasons.append("repeated-message"); score += 45
        last = self._last_by_user.get(user.lower(), 0)
        limit = max(self.slow_seconds, 8.0 if self.raid_shield else 0)
        if now - last < limit:
            reasons.append("slow-mode"); score += 35
        self._seen[fingerprint] = repeat + 1
        self._last_by_user[user.lower()] = now
        decision = "reject" if score >= 80 else "hold" if score >= 35 else "approve"
        return {"decision": decision, "score": min(100, score), "reasons": reasons,
                "user": user, "text": text}


def local_reply(character: dict, user: str, text: str) -> dict:
    """Deterministic offline brain. Honest, bounded, persona-aware."""
    character = sanitize_character(character)
    user = clean_text(user, 40) or "friend"
    text = clean_text(text, 280)
    low = text.lower()
    name = character["name"]
    if any(w in low for w in ("hello", "hi ", "bonjour", "salut", "coucou")):
        line = f"Hello {user}! I'm {name}. {character['catchphrase']}"
        action, expression = "wave", "happy"
    elif any(w in low for w in ("who are you", "tu es qui", "t'es qui", "your name", "ton nom")):
        line = f"I'm {name}, your {character['role']}. I'm an AI character, here to learn and have fun with you."
        action, expression = "point", "proud"
    elif any(w in low for w in ("dance", "danse", "music", "musique")):
        line = "Okay, tiny dance break — only music we have the rights to use!"
        action, expression = "dance", "excited"
    elif "?" in text or low.startswith(("why", "how", "what", "pourquoi", "comment", "quoi")):
        line = (f"Great question, {user}. Short answer: start with the goal, check one fact, "
                f"then take the smallest next step. Want an example about {character['topics'].split(',')[0].strip()}?")
        action, expression = "think", "thinking"
    elif any(w in low for w in ("thank", "merci", "bravo", "love", "aime")):
        line = f"Thank you, {user}! That gives me energy for the next step."
        action, expression = "heart", "kind"
    elif any(w in low for w in ("bye", "au revoir", "good night", "bonne nuit")):
        line = f"See you soon, {user}! Take care and keep creating."
        action, expression = "bow", "calm"
    else:
        line = f"I hear you, {user}. Tell me more — what should we explore together next?"
        action, expression = "point", "happy"
    return {"line": line, "action": action, "expression": expression, "source": "local-brain"}
