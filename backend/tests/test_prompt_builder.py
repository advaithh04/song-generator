import pytest
from app.models.song_attributes import SongAttributes
from app.modules.prompt_builder import build_prompt, SYSTEM_PROMPT


def _attrs(**kwargs) -> SongAttributes:
    base = dict(
        raw_prompt="test song",
        genre=["pop"],
        mood=["happy"],
        language=["english"],
        structure=["verse", "chorus", "verse", "chorus"],
    )
    base.update(kwargs)
    return SongAttributes(**base)


def test_system_prompt_is_static():
    """System prompt must not change between calls — required for cache hits."""
    a1 = _attrs(raw_prompt="song A", genre=["pop"])
    a2 = _attrs(raw_prompt="song B", genre=["rock"])
    s1, _ = build_prompt(a1)
    s2, _ = build_prompt(a2)
    assert s1 == s2
    assert s1 == SYSTEM_PROMPT


def test_user_message_contains_raw_prompt():
    attrs = _attrs(raw_prompt="a dreamy indie song")
    _, user = build_prompt(attrs)
    assert "a dreamy indie song" in user


def test_user_message_contains_genre():
    attrs = _attrs(genre=["jazz", "blues"])
    _, user = build_prompt(attrs)
    assert "jazz" in user
    assert "blues" in user


def test_user_message_contains_language():
    attrs = _attrs(language=["hindi", "english"])
    _, user = build_prompt(attrs)
    assert "hindi" in user


def test_user_message_contains_structure():
    attrs = _attrs(structure=["verse", "chorus", "bridge"])
    _, user = build_prompt(attrs)
    assert "Verse" in user or "verse" in user
    assert "Chorus" in user or "chorus" in user


def test_compact_user_message():
    attrs = _attrs()
    _, user = build_prompt(attrs)
    # Should not be bloated — under 1200 chars for a typical request
    assert len(user) < 1200


def test_non_default_rhyme_appears():
    attrs = _attrs(rhyme_style="internal rhyme")
    _, user = build_prompt(attrs)
    assert "internal rhyme" in user


def test_default_rhyme_omitted():
    attrs = _attrs(rhyme_style="balanced")
    _, user = build_prompt(attrs)
    assert "balanced" not in user


def test_include_words_appear():
    attrs = _attrs(include_words=["fire", "ocean"])
    _, user = build_prompt(attrs)
    assert "fire" in user
    assert "ocean" in user


def test_avoid_words_appear():
    attrs = _attrs(avoid_words=["clichés"])
    _, user = build_prompt(attrs)
    assert "clichés" in user


def test_explicit_content_included():
    attrs = _attrs(explicitness="explicit")
    _, user = build_prompt(attrs)
    assert "explicit" in user.lower()


def test_default_explicitness_omitted():
    attrs = _attrs(explicitness="clean")
    _, user = build_prompt(attrs)
    # "clean" is the default; no need to include it
    assert "clean" not in user.lower()
