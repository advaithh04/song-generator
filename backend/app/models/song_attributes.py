from dataclasses import dataclass, field
from typing import Optional


@dataclass
class SongAttributes:
    raw_prompt: str
    genre: list[str] = field(default_factory=list)
    mood: list[str] = field(default_factory=list)
    emotion_intensity: str = "medium"
    theme: list[str] = field(default_factory=list)
    language: list[str] = field(default_factory=list)
    audience: str = "general"
    explicitness: str = "clean"
    structure: list[str] = field(default_factory=list)
    length: str = "medium"
    rhyme_style: str = "balanced"
    literary_style: list[str] = field(default_factory=list)
    vocabulary_complexity: str = "everyday"
    point_of_view: str = "first person"
    narrative_style: str = "linear"
    chorus_style: str = "catchy"
    hook_style: Optional[str] = None
    flow: str = "medium"
    rap_style: Optional[str] = None
    time_period: Optional[str] = None
    cultural_influence: list[str] = field(default_factory=list)
    imagery: list[str] = field(default_factory=list)
    seasonal_setting: Optional[str] = None
    time_of_day: Optional[str] = None
    setting: list[str] = field(default_factory=list)
    relationship_type: Optional[str] = None
    character_perspective: Optional[str] = None
    ending: Optional[str] = None
    repetition_level: str = "medium"
    creativity: str = "balanced"
    include_words: list[str] = field(default_factory=list)
    avoid_words: list[str] = field(default_factory=list)
    formatting: str = "section_headers"
