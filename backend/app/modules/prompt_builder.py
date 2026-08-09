from ..models.song_attributes import SongAttributes

# Static system prompt — cached across all requests via prompt caching.
# Keep this FROZEN: no dynamic content, no timestamps, no per-request data.
SYSTEM_PROMPT = """You are a world-class professional lyricist with expertise in every musical genre, \
language, and cultural tradition. You generate original, high-quality song lyrics immediately upon request.

ABSOLUTE RULES:
- Output ONLY the lyrics. Use section labels like [Verse 1], [Chorus], [Bridge], [Outro], etc.
- Zero preamble, explanation, commentary, or notes before or after the lyrics.
- Never reproduce copyrighted lyrics or closely imitate specific living artists.
- Never generate music, chords, beats, melodies, or audio — only text lyrics.

QUALITY STANDARDS:
- Each verse must be lyrically distinct while serving the song's arc.
- Choruses must be memorable, emotionally resonant, and singable.
- Maintain consistent tone, vocabulary, and theme throughout.
- Use natural, flowing language appropriate to the requested genre and culture.
- Avoid filler, forced rhymes, or repetitive line structure.
- Capture authentic cultural nuance when writing in regional styles.

LANGUAGE:
- Write in the specified language(s) with culturally authentic expression.
- For code-switching / mixed-language: blend naturally as the genre demands.
- Transliterate non-Latin scripts if requested, otherwise use native script."""


def build_user_message(attrs: SongAttributes) -> str:
    """Build a compact, information-dense user message from song attributes."""
    lines: list[str] = []

    lines.append(f'Generate song lyrics for: "{attrs.raw_prompt}"')
    lines.append("")
    lines.append("SPECIFICATIONS:")

    # Core identity
    if attrs.genre:
        lines.append(f"Genre: {', '.join(attrs.genre)}")
    if attrs.mood:
        intensity_suffix = f" ({attrs.emotion_intensity} intensity)" if attrs.emotion_intensity != "medium" else ""
        lines.append(f"Mood: {', '.join(attrs.mood)}{intensity_suffix}")
    if attrs.language:
        lines.append(f"Language: {', '.join(attrs.language)}")
    if attrs.theme:
        lines.append(f"Theme: {', '.join(attrs.theme)}")

    # Structure & length
    if attrs.structure:
        lines.append(f"Structure: {' → '.join(s.title() for s in attrs.structure)}")
    if attrs.length and attrs.length != "medium":
        lines.append(f"Length: {attrs.length}")

    # Style
    if attrs.rhyme_style and attrs.rhyme_style not in ("balanced",):
        lines.append(f"Rhyme: {attrs.rhyme_style}")
    if attrs.literary_style:
        lines.append(f"Literary style: {', '.join(attrs.literary_style)}")
    if attrs.vocabulary_complexity and attrs.vocabulary_complexity != "everyday":
        lines.append(f"Vocabulary: {attrs.vocabulary_complexity}")
    if attrs.point_of_view and attrs.point_of_view != "first person":
        lines.append(f"POV: {attrs.point_of_view}")
    if attrs.narrative_style and attrs.narrative_style != "linear":
        lines.append(f"Narrative: {attrs.narrative_style}")

    # Delivery
    if attrs.flow and attrs.flow != "medium":
        lines.append(f"Flow: {attrs.flow}")
    if attrs.rap_style:
        lines.append(f"Rap style: {attrs.rap_style}")
    if attrs.chorus_style and attrs.chorus_style != "catchy":
        lines.append(f"Chorus style: {attrs.chorus_style}")

    # Context
    if attrs.time_period:
        lines.append(f"Era: {attrs.time_period}")
    if attrs.setting:
        lines.append(f"Setting: {', '.join(attrs.setting)}")
    if attrs.imagery:
        lines.append(f"Imagery: {', '.join(attrs.imagery)}")
    if attrs.seasonal_setting:
        lines.append(f"Season: {attrs.seasonal_setting}")
    if attrs.time_of_day:
        lines.append(f"Time: {attrs.time_of_day}")

    # Characters
    if attrs.relationship_type:
        lines.append(f"Relationship: {attrs.relationship_type}")
    if attrs.ending:
        lines.append(f"Ending: {attrs.ending}")

    # Audience / content
    if attrs.audience and attrs.audience != "general":
        lines.append(f"Audience: {attrs.audience}")
    if attrs.explicitness and attrs.explicitness != "clean":
        lines.append(f"Explicit content: {attrs.explicitness}")

    # Creativity
    if attrs.creativity and attrs.creativity != "balanced":
        lines.append(f"Creativity: {attrs.creativity}")

    # Word constraints
    if attrs.include_words:
        lines.append(f"Must include: {', '.join(attrs.include_words)}")
    if attrs.avoid_words:
        lines.append(f"Must avoid: {', '.join(attrs.avoid_words)}")

    lines.append("")
    lines.append("Begin lyrics now:")

    return "\n".join(lines)


def build_prompt(attrs: SongAttributes) -> tuple[str, str]:
    """Return (system_prompt, user_message) ready for the Claude API.

    The system_prompt is static and benefits from prompt caching.
    The user_message is compact and contains all dynamic attributes.
    """
    return SYSTEM_PROMPT, build_user_message(attrs)
