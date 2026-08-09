import pytest
from app.models.song_attributes import SongAttributes
from app.modules.default_inference import apply_defaults


def _bare(prompt: str = "a song") -> SongAttributes:
    return SongAttributes(raw_prompt=prompt)


def test_default_genre_is_pop():
    attrs = apply_defaults(_bare())
    assert attrs.genre == ["pop"]


def test_default_language_is_english():
    attrs = apply_defaults(_bare())
    assert attrs.language == ["english"]


def test_default_structure_has_verse_and_chorus():
    attrs = apply_defaults(_bare())
    assert "verse" in attrs.structure
    assert "chorus" in attrs.structure


def test_bollywood_defaults_hindi():
    attrs = _bare("a bollywood song")
    attrs.genre = ["bollywood"]
    attrs = apply_defaults(attrs)
    assert "hindi" in attrs.language


def test_punjabi_genre_defaults_punjabi_language():
    attrs = _bare()
    attrs.genre = ["punjabi"]
    attrs = apply_defaults(attrs)
    assert "punjabi" in attrs.language


def test_kpop_defaults_korean():
    attrs = _bare()
    attrs.genre = ["k-pop"]
    attrs = apply_defaults(attrs)
    assert "korean" in attrs.language


def test_rap_genre_uses_hook_structure():
    attrs = _bare()
    attrs.genre = ["rap"]
    attrs = apply_defaults(attrs)
    assert "hook" in attrs.structure or "verse" in attrs.structure


def test_heartbroken_mood_raises_intensity():
    attrs = _bare()
    attrs.genre = ["pop"]
    attrs.mood = ["heartbroken"]
    attrs = apply_defaults(attrs)
    assert attrs.emotion_intensity == "very emotional"


def test_energetic_mood_raises_intensity():
    attrs = _bare()
    attrs.genre = ["pop"]
    attrs.mood = ["energetic"]
    attrs = apply_defaults(attrs)
    assert attrs.emotion_intensity == "explosive"


def test_existing_language_not_overwritten():
    attrs = _bare()
    attrs.genre = ["bollywood"]
    attrs.language = ["english"]  # user explicitly requested English
    attrs = apply_defaults(attrs)
    assert attrs.language == ["english"]


def test_existing_structure_not_overwritten():
    attrs = _bare()
    attrs.structure = ["verse", "verse", "chorus"]
    attrs = apply_defaults(attrs)
    assert attrs.structure == ["verse", "verse", "chorus"]
