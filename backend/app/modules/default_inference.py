from ..models.song_attributes import SongAttributes

# Genres that imply a non-English default language
_GENRE_LANGUAGE_DEFAULTS: dict[str, list[str]] = {
    "bollywood": ["hindi"],
    "ghazal": ["urdu"],
    "qawwali": ["urdu"],
    "sufi": ["urdu"],
    "bhajan": ["hindi"],
    "carnatic": ["tamil"],
    "tamil melody": ["tamil"],
    "telugu melody": ["telugu"],
    "punjabi": ["punjabi"],
    "k-pop": ["korean"],
    "j-pop": ["japanese"],
    "reggaeton": ["spanish"],
    "latin pop": ["spanish"],
    "flamenco": ["spanish"],
}

_DEFAULT_STRUCTURE = ["verse", "chorus", "verse", "chorus", "bridge", "chorus"]

_RAP_DEFAULT_STRUCTURE = [
    "verse", "hook", "verse", "hook", "bridge", "hook"
]

_BOLLYWOOD_STRUCTURE = [
    "mukhda", "antara", "mukhda", "antara", "mukhda"
]


def apply_defaults(attrs: SongAttributes) -> SongAttributes:
    """Fill in any missing attributes with intelligent, context-aware defaults."""

    # --- Genre ---
    if not attrs.genre:
        # Infer from mood / theme clues already on the object
        if attrs.rap_style or "rap" in attrs.raw_prompt.lower():
            attrs.genre = ["rap"]
        else:
            attrs.genre = ["pop"]

    # --- Mood ---
    if not attrs.mood:
        # Infer from theme
        theme_mood_map = {
            "breakup": ["sad"],
            "missing someone": ["melancholic"],
            "love": ["romantic"],
            "success": ["triumphant"],
            "ambition": ["motivational"],
            "anxiety": ["dark"],
            "moving away": ["melancholic"],
            "mental health": ["emotional"],
            "faith": ["spiritual"],
            "nightlife": ["energetic"],
        }
        inferred = []
        for theme in attrs.theme:
            if theme in theme_mood_map:
                inferred.extend(theme_mood_map[theme])
        attrs.mood = inferred if inferred else ["neutral"]

    # --- Language ---
    if not attrs.language:
        inferred_lang: list[str] = []
        for genre in attrs.genre:
            if genre in _GENRE_LANGUAGE_DEFAULTS:
                inferred_lang = _GENRE_LANGUAGE_DEFAULTS[genre]
                break
        attrs.language = inferred_lang if inferred_lang else ["english"]

    # --- Structure ---
    if not attrs.structure:
        is_rap = any(g in ["rap", "hip hop", "trap", "drill"] for g in attrs.genre)
        is_bollywood = any(g in ["bollywood", "ghazal"] for g in attrs.genre)
        if is_bollywood:
            attrs.structure = _BOLLYWOOD_STRUCTURE
        elif is_rap:
            attrs.structure = _RAP_DEFAULT_STRUCTURE
        else:
            attrs.structure = _DEFAULT_STRUCTURE

    # --- Length ---
    # Already defaulted to "medium" in dataclass

    # --- Rhyme style ---
    # Default varies by genre
    if attrs.rhyme_style == "balanced":
        if any(g in ["rap", "hip hop", "trap", "drill"] for g in attrs.genre):
            attrs.rhyme_style = "dense rhyme"
        elif any(g in ["folk", "country", "blues"] for g in attrs.genre):
            attrs.rhyme_style = "perfect rhyme"
        elif any(g in ["ambient", "experimental", "jazz"] for g in attrs.genre):
            attrs.rhyme_style = "near rhyme"

    # --- Chorus style ---
    if any(w in attrs.raw_prompt.lower() for w in ["anthem", "sing-along", "singalong"]):
        attrs.chorus_style = "anthemic"

    # --- Flow ---
    if attrs.flow == "medium":
        if any(g in ["trap", "drill"] for g in attrs.genre):
            attrs.flow = "triplets"
        elif any(g in ["boom bap", "old school"] for g in attrs.genre):
            attrs.flow = "medium"

    # --- Emotion intensity default by mood ---
    if attrs.emotion_intensity == "medium":
        if any(m in attrs.mood for m in ["heartbroken", "devastating"]):
            attrs.emotion_intensity = "very emotional"
        elif any(m in attrs.mood for m in ["energetic", "aggressive", "epic"]):
            attrs.emotion_intensity = "explosive"

    # --- Point of view ---
    if attrs.relationship_type == "duet" and attrs.point_of_view == "first person":
        attrs.point_of_view = "alternating"

    return attrs
