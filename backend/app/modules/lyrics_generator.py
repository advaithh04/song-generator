import os
from typing import AsyncIterator
from groq import AsyncGroq

from ..models.song_attributes import SongAttributes
from .prompt_builder import build_prompt

MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

_client = AsyncGroq(api_key=os.getenv("GROQ_API_KEY"))

_PRONUNCIATION_SYSTEM = """You are a pronunciation guide generator.

Given song lyrics in any language, rewrite them so every non-English word is replaced with how it sounds in English letters (romanization / transliteration).

Rules:
- Keep section labels exactly as-is: [Verse 1], [Chorus], [Bridge], etc.
- Keep the same line breaks and structure as the original.
- Replace every non-English word with its English pronunciation spelling.
- English words stay unchanged.
- Do NOT translate anything — only show how to pronounce.
- Be accurate to the actual sounds of the language (e.g. Hindi 'दिल' → 'dil', Punjabi 'ਤੇਰਾ' → 'tera').
- Output only the pronunciation version, no explanation."""

_FOLLOWUP_SYSTEM = """You are an expert lyricist and songwriter.

You will receive existing song lyrics and a follow-up instruction from the user.
Apply the instruction to the lyrics and output the updated version.

Rules:
- Output ONLY the lyrics with section labels like [Verse 1], [Chorus], [Bridge], etc.
- No preamble, explanation, or commentary.
- If the instruction is to translate, write the full song in that language.
- If the instruction changes style/mood/theme, rewrite accordingly while keeping the song structure.
- Never reproduce copyrighted lyrics."""


async def generate_lyrics_stream(attrs: SongAttributes) -> AsyncIterator[str]:
    """Stream lyric tokens from Groq (llama-3.3-70b). Free tier, very fast."""
    system_prompt, user_message = build_prompt(attrs)

    stream = await _client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": user_message},
        ],
        max_tokens=2048,
        temperature=0.9,
        stream=True,
    )

    async for chunk in stream:
        text = chunk.choices[0].delta.content
        if text:
            yield text


async def generate_pronunciation_stream(lyrics: str) -> AsyncIterator[str]:
    """Stream English-pronunciation version of the given lyrics."""
    stream = await _client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": _PRONUNCIATION_SYSTEM},
            {"role": "user",   "content": f"Here are the lyrics:\n\n{lyrics}"},
        ],
        max_tokens=2048,
        temperature=0.2,
        stream=True,
    )

    async for chunk in stream:
        text = chunk.choices[0].delta.content
        if text:
            yield text


async def generate_followup_stream(lyrics: str, instruction: str) -> AsyncIterator[str]:
    """Apply a follow-up instruction to existing lyrics and stream the result."""
    stream = await _client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": _FOLLOWUP_SYSTEM},
            {"role": "user", "content": f"Here are the current lyrics:\n\n{lyrics}\n\n---\n\nInstruction: {instruction}"},
        ],
        max_tokens=2048,
        temperature=0.85,
        stream=True,
    )

    async for chunk in stream:
        text = chunk.choices[0].delta.content
        if text:
            yield text
