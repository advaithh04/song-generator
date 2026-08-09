import pytest
from app.modules.attribute_extractor import extract_attributes


def test_sad_indie_genre_and_mood():
    attrs = extract_attributes("Write a sad indie song about missing someone after moving away")
    assert "indie" in attrs.genre
    assert "sad" in attrs.mood


def test_missing_someone_theme():
    attrs = extract_attributes("A sad song about missing someone")
    assert "missing someone" in attrs.theme or "sad" in attrs.mood


def test_bollywood_duet():
    attrs = extract_attributes("Romantic Bollywood duet between two people who secretly love each other")
    assert "bollywood" in attrs.genre
    assert "romantic" in attrs.mood
    # Duet detection
    assert attrs.point_of_view in ("alternating", "dialogue")


def test_punjabi_rap_ambition():
    attrs = extract_attributes("Make a high-energy Punjabi rap about ambition with lots of internal rhymes")
    assert "punjabi" in attrs.genre or "rap" in attrs.genre
    assert "energetic" in attrs.mood or attrs.emotion_intensity == "explosive"
    assert "ambition" in attrs.theme
    assert attrs.rhyme_style == "internal rhyme"


def test_90s_rock_anthem():
    attrs = extract_attributes("A 90s rock anthem about overcoming anxiety")
    assert "rock" in attrs.genre
    assert attrs.time_period == "90s"
    assert "anxiety" in attrs.theme


def test_explicit_content_flag():
    attrs = extract_attributes("A rap song with profanity allowed")
    assert attrs.explicitness == "explicit"


def test_clean_flag():
    attrs = extract_attributes("A family-friendly pop song about summer")
    assert attrs.explicitness == "clean"
    assert attrs.audience == "family"


def test_multiple_genres():
    attrs = extract_attributes("Pop rock with EDM influence")
    assert "pop" in attrs.genre
    assert "rock" in attrs.genre
    assert "edm" in attrs.genre


def test_short_length():
    attrs = extract_attributes("Write a very short pop song")
    assert attrs.length == "very short"


def test_language_korean():
    attrs = extract_attributes("A K-pop song in Korean")
    assert "k-pop" in attrs.genre
    assert "korean" in attrs.language


def test_internal_rhyme_detection():
    attrs = extract_attributes("A rap with lots of internal rhymes")
    assert attrs.rhyme_style == "internal rhyme"


def test_time_of_day_midnight():
    attrs = extract_attributes("A song set at midnight in the city")
    assert attrs.time_of_day == "midnight"
    assert "city" in attrs.setting


def test_dense_rhyme_punjabi():
    attrs = extract_attributes("Punjabi rap with lots of internal rhymes")
    assert attrs.rhyme_style == "internal rhyme"
