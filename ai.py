"""Sun'iy intellekt xizmati (OpenAI-mos API: OpenAI, Groq, OpenRouter va boshqalar)."""
import html
import logging
import re

from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AsyncOpenAI,
    AuthenticationError,
    RateLimitError,
)

from config import Config

log = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "Sen ABDULLOH AI — aqlli, xushmuomala va foydali yordamchisan. "
    "Foydalanuvchi bilan doim sof o'zbek tilida (lotin yozuvida) gaplash, "
    "agar u boshqa tilda yozib, o'sha tilda javob so'ramasa. "
    "Javoblaring aniq, tushunarli va tartibli bo'lsin; kerak bo'lsa ro'yxat va qisqa "
    "bo'limlardan foydalan. Bilmagan narsangni o'ylab topma — ochiq ayt."
)


class AIError(Exception):
    """Foydalanuvchiga ko'rsatiladigan tushunarli xato."""


class AIService:
    def __init__(self, cfg: Config):
        self.model = cfg.ai_model
        self.enabled = bool(cfg.ai_api_key)
        self.client = (
            AsyncOpenAI(api_key=cfg.ai_api_key, base_url=cfg.ai_base_url, timeout=40, max_retries=1)
            if self.enabled
            else None
        )

    async def ask(self, history: list[dict], question: str) -> str:
        messages = [{"role": "system", "content": SYSTEM_PROMPT}, *history,
                    {"role": "user", "content": question}]
        try:
            resp = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=1200,
            )
        except AuthenticationError:
            log.error("AI_API_KEY noto'g'ri")
            raise AIError("🔑 AI kaliti noto'g'ri. Admin sozlamalarni tekshirishi kerak.")
        except RateLimitError:
            raise AIError("🚦 So'rovlar juda ko'p. Bir daqiqadan so'ng qayta urinib ko'ring.")
        except (APIConnectionError, APITimeoutError):
            raise AIError("🌐 AI serveriga ulanib bo'lmadi. Birozdan so'ng urinib ko'ring.")
        except APIStatusError as e:
            log.error("AI API xatosi: %s %s", e.status_code, e.message)
            raise AIError("⚠️ AI xizmatida xatolik yuz berdi. Keyinroq urinib ko'ring.")

        answer = (resp.choices[0].message.content or "").strip()
        if not answer:
            raise AIError("🤔 Javob topilmadi. Savolni boshqacha yozib ko'ring.")
        return answer


# --- Markdown -> Telegram HTML ----------------------------------------------
_CODE_BLOCK = re.compile(r"```[\w+\-]*\n?(.*?)```", re.S)


def _inline(text: str) -> str:
    s = html.escape(text, quote=False)
    s = re.sub(r"`([^`\n]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"__(.+?)__", r"<b>\1</b>", s)
    s = re.sub(r"(?m)^#{1,6}\s*(.+)$", r"<b>\1</b>", s)
    s = re.sub(r"(?m)^(\s*)[\*\-]\s+", r"\1• ", s)
    return s


def md_to_html(text: str) -> str:
    parts = _CODE_BLOCK.split(text)
    out = []
    for i, part in enumerate(parts):
        if i % 2:
            out.append(f"<pre>{html.escape(part.strip(), quote=False)}</pre>")
        else:
            out.append(_inline(part))
    return "".join(out).strip()


def split_text(text: str, limit: int = 3500) -> list[str]:
    """Uzun javobni Telegram limitiga mos bo'laklarga ajratadi."""
    chunks, current = [], ""
    for line in text.split("\n"):
        while len(line) > limit:
            if current:
                chunks.append(current)
                current = ""
            chunks.append(line[:limit])
            line = line[limit:]
        if len(current) + len(line) + 1 > limit:
            chunks.append(current)
            current = line
        else:
            current = f"{current}\n{line}" if current else line
    if current:
        chunks.append(current)
    return chunks or [text]
