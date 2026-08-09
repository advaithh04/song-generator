import re
from ..models.song_attributes import SongAttributes

# ---------------------------------------------------------------------------
# Keyword maps: label -> list of trigger phrases (matched case-insensitively)
# ---------------------------------------------------------------------------

GENRE_MAP: dict[str, list[str]] = {
    "pop": ["pop"],
    "rock": ["rock"],
    "indie": ["indie"],
    "alternative": ["alternative", "alt rock", "alt-rock"],
    "folk": ["folk"],
    "country": ["country"],
    "blues": ["blues"],
    "jazz": ["jazz"],
    "soul": ["soul"],
    "r&b": ["r&b", "rnb", "r and b", "rhythm and blues"],
    "hip hop": ["hip hop", "hip-hop", "hiphop"],
    "rap": ["rap"],
    "trap": ["trap"],
    "drill": ["drill"],
    "edm": ["edm", "electronic dance music", "electronic dance"],
    "house": ["house music"],
    "techno": ["techno"],
    "lo-fi": ["lo-fi", "lofi", "lo fi"],
    "classical": ["classical", "classical-inspired"],
    "metal": ["metal", "heavy metal"],
    "punk": ["punk"],
    "gospel": ["gospel"],
    "reggae": ["reggae"],
    "dancehall": ["dancehall"],
    "afrobeats": ["afrobeats", "afrobeat", "afro beats"],
    "k-pop": ["k-pop", "kpop", "k pop"],
    "j-pop": ["j-pop", "jpop", "j pop"],
    "bollywood": ["bollywood"],
    "ghazal": ["ghazal"],
    "qawwali": ["qawwali"],
    "sufi": ["sufi"],
    "bhajan": ["bhajan"],
    "carnatic": ["carnatic"],
    "tamil melody": ["tamil melody"],
    "telugu melody": ["telugu melody"],
    "punjabi": ["punjabi"],
    "latin pop": ["latin pop"],
    "latin": ["latin"],
    "reggaeton": ["reggaeton"],
    "flamenco": ["flamenco"],
    "synthwave": ["synthwave", "synth wave"],
    "vaporwave": ["vaporwave", "vapor wave"],
    "ambient": ["ambient"],
    "experimental": ["experimental"],
}

MOOD_MAP: dict[str, list[str]] = {
    "happy": ["happy", "joyful", "upbeat", "cheerful"],
    "sad": ["sad", "sorrowful", "unhappy"],
    "heartbroken": ["heartbroken", "heartbreak", "broken heart"],
    "romantic": ["romantic", "romance"],
    "hopeful": ["hopeful", "hope", "optimistic"],
    "dark": ["dark", "gloomy", "bleak"],
    "aggressive": ["aggressive", "fierce"],
    "energetic": ["energetic", "energy", "high-energy", "high energy", "hype"],
    "dreamy": ["dreamy", "dream-like", "ethereal"],
    "melancholic": ["melancholic", "melancholy", "wistful"],
    "nostalgic": ["nostalgic", "nostalgia", "reminiscing"],
    "peaceful": ["peaceful", "calm", "serene", "relaxing", "chill"],
    "confident": ["confident", "confidence", "bold"],
    "powerful": ["powerful", "empowering"],
    "motivational": ["motivational", "motivating", "inspiring", "inspirational"],
    "funny": ["funny", "humorous", "comedic", "witty", "silly"],
    "playful": ["playful"],
    "emotional": ["emotional", "touching", "moving"],
    "bittersweet": ["bittersweet"],
    "mysterious": ["mysterious", "mystery", "cryptic"],
    "triumphant": ["triumphant", "triumph", "victorious"],
    "spiritual": ["spiritual", "sacred", "divine"],
    "angry": ["angry", "anger", "rage", "furious"],
    "chaotic": ["chaotic", "chaos", "frantic"],
    "cinematic": ["cinematic"],
    "epic": ["epic"],
}

INTENSITY_MAP: dict[str, list[str]] = {
    "very subtle": ["very subtle", "understated", "gentle feel"],
    "devastating": ["devastating", "heartbreaking", "crushing"],
    "explosive": ["explosive", "extreme", "very intense"],
    "reserved": ["reserved", "controlled"],
    "very emotional": ["very emotional", "deeply emotional"],
}

THEME_MAP: dict[str, list[str]] = {
    "love": ["love", "in love"],
    "breakup": ["breakup", "break up", "breaking up", "split up", "separation"],
    "self growth": ["self-growth", "self growth", "personal growth", "self-discovery"],
    "family": ["family", "parents"],
    "friendship": ["friendship", "friends"],
    "betrayal": ["betrayal", "betrayed", "backstab", "cheating"],
    "success": ["success", "winning", "achievement"],
    "failure": ["failure", "defeat"],
    "ambition": ["ambition", "ambitious", "dream big", "goals"],
    "loneliness": ["loneliness", "lonely", "alone", "isolation"],
    "missing someone": ["missing someone", "missing her", "missing him", "miss you"],
    "travel": ["travel", "journey", "road trip"],
    "nature": ["nature", "wilderness"],
    "nightlife": ["nightlife", "party", "club"],
    "faith": ["faith", "god", "prayer"],
    "mental health": ["mental health", "healing"],
    "depression": ["depression", "depressed"],
    "anxiety": ["anxiety", "anxious", "overcoming anxiety"],
    "loss": ["loss", "grief", "gone"],
    "identity": ["identity", "who i am"],
    "childhood": ["childhood", "growing up", "memories"],
    "money": ["money", "wealth", "rich", "cash"],
    "technology": ["technology", "tech", "digital"],
    "space": ["outer space", "universe", "galaxy"],
    "fantasy": ["fantasy", "magical", "mystical"],
    "social media": ["social media", "instagram"],
    "moving away": ["moving away", "moved away", "moving on"],
    "overcoming": ["overcoming", "overcome"],
}

LANGUAGE_MAP: dict[str, list[str]] = {
    "english": ["english"],
    "hindi": ["hindi"],
    "urdu": ["urdu"],
    "punjabi": ["punjabi"],
    "spanish": ["spanish"],
    "french": ["french"],
    "german": ["german"],
    "italian": ["italian"],
    "japanese": ["japanese"],
    "korean": ["korean"],
    "tamil": ["tamil"],
    "telugu": ["telugu"],
    "malayalam": ["malayalam"],
    "gujarati": ["gujarati"],
    "marathi": ["marathi"],
    "bengali": ["bengali"],
    "arabic": ["arabic"],
    "portuguese": ["portuguese"],
    "russian": ["russian"],
    "chinese": ["chinese", "mandarin"],
}

# Detect code-switching / mixed language patterns
MIXED_LANGUAGE_PATTERNS = [
    (r"english.{1,20}hindi|hindi.{1,20}english", ["english", "hindi"]),
    (r"english.{1,20}urdu|urdu.{1,20}english", ["english", "urdu"]),
    (r"english.{1,20}spanish|spanish.{1,20}english", ["english", "spanish"]),
    (r"mostly english.{1,30}(?:hindi|spanish|french|korean|japanese) chorus", None),
    (r"code.?switch", None),
    (r"mix.{1,10}(?:languages?|lingual)", None),
]

TIME_PERIOD_MAP: dict[str, list[str]] = {
    "80s": ["80s", "1980s", "eighties", "80's"],
    "90s": ["90s", "1990s", "nineties", "90's"],
    "2000s": ["2000s", "y2k", "millennium", "early 2000"],
    "2010s": ["2010s", "twenty tens"],
    "modern": ["modern", "contemporary"],
    "retro": ["retro", "vintage", "old school", "oldschool"],
    "futuristic": ["futuristic", "future"],
    "timeless": ["timeless", "classic", "evergreen"],
}

STRUCTURE_KEYWORDS: dict[str, list[str]] = {
    "intro": ["intro", "introduction"],
    "verse": ["verse"],
    "pre-chorus": ["pre-chorus", "prechorus", "pre chorus"],
    "chorus": ["chorus"],
    "hook": ["hook"],
    "post-chorus": ["post-chorus", "post chorus"],
    "drop": ["drop"],
    "bridge": ["bridge"],
    "breakdown": ["breakdown"],
    "rap verse": ["rap verse"],
    "interlude": ["interlude"],
    "outro": ["outro"],
    "freestyle": ["freestyle"],
}

SETTING_MAP: dict[str, list[str]] = {
    "beach": ["beach", "seaside", "shore"],
    "forest": ["forest", "woods"],
    "city": ["city", "urban", "downtown", "streets"],
    "village": ["village", "rural", "countryside"],
    "college": ["college", "university", "campus"],
    "train": ["train", "railway"],
    "road trip": ["road trip", "highway"],
    "cafe": ["cafe", "coffee shop"],
    "apartment": ["apartment"],
    "outer space": ["outer space"],
    "fantasy world": ["fantasy world", "magical realm"],
}

IMAGERY_MAP: dict[str, list[str]] = {
    "ocean": ["ocean", "sea", "waves"],
    "rain": ["rain", "storm", "thunder"],
    "fire": ["fire", "flames", "burning"],
    "night": ["night", "midnight", "darkness"],
    "stars": ["stars", "universe"],
    "mountains": ["mountain", "peaks", "summit"],
    "neon": ["neon", "glow"],
    "vintage": ["vintage", "retro"],
    "nature": ["nature", "trees"],
    "city": ["city lights", "skyline"],
}

RELATIONSHIP_MAP: dict[str, list[str]] = {
    "lovers": ["lover", "couple", "boyfriend", "girlfriend", "partner"],
    "friends": ["friend", "friendship", "buddy"],
    "former lovers": ["ex", "former lover", "old flame", "past relationship"],
    "parent-child": ["parent", "mother", "father", "child", "mom", "dad"],
    "siblings": ["sibling", "brother", "sister"],
    "strangers": ["strangers"],
    "enemies": ["enemy", "enemies", "rival"],
    "duet": ["duet", "two people", "two characters"],
    "self": ["inner self", "reflection"],
}

SEASON_MAP: dict[str, list[str]] = {
    "summer": ["summer", "hot summer"],
    "winter": ["winter", "cold", "snow"],
    "spring": ["spring", "bloom"],
    "autumn": ["autumn", "fall", "leaves"],
    "rainy season": ["rainy season", "monsoon"],
}

TIME_OF_DAY_MAP: dict[str, list[str]] = {
    "morning": ["morning", "sunrise", "dawn"],
    "afternoon": ["afternoon", "midday"],
    "sunset": ["sunset", "dusk", "evening", "golden hour"],
    "midnight": ["midnight", "late night"],
}

EXPLICITNESS_MAP: dict[str, list[str]] = {
    "explicit": ["explicit", "nsfw", "profanity allowed", "with profanity", "swear", "curse words"],
    "clean": ["clean", "radio edit", "family-friendly", "no profanity", "no swearing"],
}

LENGTH_MAP: dict[str, list[str]] = {
    "very short": ["very short", "tiny", "brief"],
    "short": ["short song", "short lyrics"],
    "long": ["long song", "extended", "longer"],
    "very long": ["very long", "epic length"],
}

RHYME_MAP: dict[str, list[str]] = {
    "perfect rhyme": ["perfect rhyme", "strict rhyme", "classic rhyme"],
    "near rhyme": ["near rhyme", "slant rhyme", "half rhyme"],
    "internal rhyme": ["internal rhyme", "internal rhymes"],
    "multi-syllabic": ["multi-syllabic", "multisyllabic", "complex rhyme"],
    "no rhyme": ["no rhyme", "free verse", "unrhymed"],
    "dense rhyme": ["dense rhyme", "heavy rhyme", "lots of rhymes", "lots of internal rhymes"],
}

RAP_STYLE_MAP: dict[str, list[str]] = {
    "boom bap": ["boom bap"],
    "conscious": ["conscious rap", "political rap"],
    "storytelling": ["storytelling rap", "narrative rap"],
    "battle": ["battle rap", "diss track"],
    "melodic rap": ["melodic rap", "sing rap"],
    "old school": ["old school rap", "classic rap"],
}

LITERARY_STYLE_MAP: dict[str, list[str]] = {
    "metaphorical": ["metaphorical", "metaphors"],
    "storytelling": ["storytelling", "narrative", "story"],
    "poetic": ["poetic", "poetry"],
    "conversational": ["conversational", "dialogue"],
    "abstract": ["abstract"],
    "symbolic": ["symbolic", "symbolism"],
    "minimalist": ["minimalist", "minimal"],
    "complex": ["complex", "layered"],
}

CREATIVITY_MAP: dict[str, list[str]] = {
    "highly creative": ["creative", "unique", "innovative", "original", "experimental", "unconventional"],
    "conservative": ["traditional", "conventional", "classic style"],
}

AUDIENCE_MAP: dict[str, list[str]] = {
    "kids": ["for kids", "children's song", "kids song"],
    "teenagers": ["teen", "teenage", "youth"],
    "adults": ["adult", "mature audience"],
    "family": ["family-friendly", "all ages"],
}

POV_MAP: dict[str, list[str]] = {
    "second person": ["second person", "talking to you", "directed at", "you feel"],
    "third person": ["third person", "about someone", "about them"],
    "alternating": ["alternating", "switching", "duet perspective"],
    "dialogue": ["dialogue", "conversation between"],
}

ENDING_MAP: dict[str, list[str]] = {
    "happy": ["happy ending"],
    "sad": ["sad ending", "tragic ending"],
    "open ended": ["open ended", "ambiguous ending"],
    "bittersweet": ["bittersweet ending"],
    "hopeful": ["hopeful ending"],
    "twist": ["twist ending", "surprise ending"],
}

ANTHEM_KEYWORDS = ["anthem", "anthem-style", "fight song", "rally"]
DUET_KEYWORDS = ["duet", "two people", "two voices", "two characters secretly"]


def _find_matches(text: str, keyword_map: dict[str, list[str]]) -> list[str]:
    """Return all keys whose trigger phrases appear in text (word-boundary matched)."""
    results = []
    for label, phrases in keyword_map.items():
        for phrase in phrases:
            pattern = r"(?<!\w)" + re.escape(phrase) + r"(?!\w)"
            if re.search(pattern, text, re.IGNORECASE):
                results.append(label)
                break
    return results


def _find_first(text: str, keyword_map: dict[str, list[str]]) -> str | None:
    """Return the first matching key, or None."""
    matches = _find_matches(text, keyword_map)
    return matches[0] if matches else None


def _detect_mixed_language(text: str) -> list[str] | None:
    """Detect explicit mixed-language requests like 'English chorus with Hindi verses'."""
    lower = text.lower()
    for pattern, langs in MIXED_LANGUAGE_PATTERNS:
        if re.search(pattern, lower):
            if langs:
                return langs
            # Generic mixed — extract individual languages from text
            detected = _find_matches(lower, LANGUAGE_MAP)
            return detected if len(detected) >= 2 else None
    return None


def _detect_structure_from_text(text: str) -> list[str]:
    """Extract an explicit song structure if described in the prompt."""
    lower = text.lower()
    found = _find_matches(lower, STRUCTURE_KEYWORDS)
    return found


def _extract_include_avoid(text: str) -> tuple[list[str], list[str]]:
    """Extract explicit include/avoid word constraints."""
    include: list[str] = []
    avoid: list[str] = []

    inc_match = re.search(r"include (?:the word[s]?|phrase[s]?)?\s*[\"']?([^\"'\n,]+)[\"']?", text, re.IGNORECASE)
    if inc_match:
        include = [w.strip() for w in inc_match.group(1).split(",") if w.strip()]

    avoid_match = re.search(r"(?:avoid|no|without)(?: the)?(?: word[s]?)?\s*[\"']?([^\"'\n,]+)[\"']?", text, re.IGNORECASE)
    if avoid_match:
        raw = avoid_match.group(1).strip()
        # Exclude common false positives
        if raw not in ("profanity", "swearing", "rhyme", "clichés", "cliches", "slang", "filler", "repetition"):
            avoid = [w.strip() for w in raw.split(",") if w.strip()]

    if re.search(r"no clich[eé]s?", text, re.IGNORECASE):
        avoid.append("clichés")
    if re.search(r"no slang", text, re.IGNORECASE):
        avoid.append("slang")
    if re.search(r"no filler", text, re.IGNORECASE):
        avoid.append("filler words")

    return include, avoid


def extract_attributes(prompt: str) -> SongAttributes:
    """Deterministically extract song attributes from a natural language prompt."""
    attrs = SongAttributes(raw_prompt=prompt)
    lower = prompt.lower()

    # --- Genre ---
    attrs.genre = _find_matches(lower, GENRE_MAP)
    # Detect anthem style as a genre hint
    if any(kw in lower for kw in ANTHEM_KEYWORDS):
        if "rock" not in attrs.genre:
            attrs.genre.append("rock")

    # --- Mood ---
    attrs.mood = _find_matches(lower, MOOD_MAP)

    # --- Emotion intensity ---
    intensity = _find_first(lower, INTENSITY_MAP)
    if intensity:
        attrs.emotion_intensity = intensity
    elif any(w in lower for w in ["very", "deeply", "devastat", "heartbreak", "crushing"]):
        attrs.emotion_intensity = "very emotional"
    elif any(w in lower for w in ["explosive", "intense", "extreme", "high-energy", "high energy"]):
        attrs.emotion_intensity = "explosive"

    # --- Theme ---
    attrs.theme = _find_matches(lower, THEME_MAP)
    if any(kw in lower for kw in ANTHEM_KEYWORDS):
        attrs.theme.append("success")

    # --- Language ---
    mixed = _detect_mixed_language(lower)
    if mixed:
        attrs.language = mixed
    else:
        attrs.language = _find_matches(lower, LANGUAGE_MAP)
        # Punjabi genre implies Punjabi language
        if "punjabi" in attrs.genre and "punjabi" not in attrs.language:
            attrs.language.append("punjabi")

    # --- Audience ---
    audience = _find_first(lower, AUDIENCE_MAP)
    if audience:
        attrs.audience = audience

    # --- Explicitness ---
    explicit = _find_first(lower, EXPLICITNESS_MAP)
    if explicit:
        attrs.explicitness = explicit

    # --- Structure ---
    # Only extract if user explicitly specifies structural terms
    structure_hints = _detect_structure_from_text(lower)
    if len(structure_hints) >= 2:
        attrs.structure = structure_hints

    # --- Length ---
    length = _find_first(lower, LENGTH_MAP)
    if length:
        attrs.length = length
    elif re.search(r"\b(\d+)\s*verse", lower):
        # Number of verses mentioned → estimate length
        n = int(re.search(r"\b(\d+)\s*verse", lower).group(1))
        attrs.length = "long" if n >= 3 else "medium"
    elif re.search(r"few lines|brief|quick", lower):
        attrs.length = "short"

    # --- Rhyme style ---
    rhyme = _find_first(lower, RHYME_MAP)
    if rhyme:
        attrs.rhyme_style = rhyme

    # --- Literary style ---
    attrs.literary_style = _find_matches(lower, LITERARY_STYLE_MAP)

    # --- Vocabulary complexity ---
    if any(w in lower for w in ["simple", "easy", "elementary", "basic"]):
        if "words" in lower or "language" in lower or "vocabulary" in lower:
            attrs.vocabulary_complexity = "simple"
    elif any(w in lower for w in ["advanced", "sophisticated", "poetic", "shakespearean"]):
        attrs.vocabulary_complexity = "advanced"

    # --- Point of view ---
    pov = _find_first(lower, POV_MAP)
    if pov:
        attrs.point_of_view = pov
    if any(kw in lower for kw in DUET_KEYWORDS):
        attrs.point_of_view = "alternating"
        if "lovers" not in (attrs.relationship_type or ""):
            attrs.relationship_type = "lovers"

    # --- Narrative style ---
    if re.search(r"letter|diary|written to", lower):
        attrs.narrative_style = "letter"
    elif re.search(r"flashback|remember when|back when", lower):
        attrs.narrative_style = "flashbacks"
    elif re.search(r"conversation|dialogue|talking to", lower):
        attrs.narrative_style = "conversation"

    # --- Rap style ---
    rap_style = _find_first(lower, RAP_STYLE_MAP)
    if rap_style:
        attrs.rap_style = rap_style

    # --- Time period ---
    period = _find_first(lower, TIME_PERIOD_MAP)
    if period:
        attrs.time_period = period

    # --- Imagery ---
    attrs.imagery = _find_matches(lower, IMAGERY_MAP)

    # --- Seasonal setting ---
    season = _find_first(lower, SEASON_MAP)
    if season:
        attrs.seasonal_setting = season

    # --- Time of day ---
    tod = _find_first(lower, TIME_OF_DAY_MAP)
    if tod:
        attrs.time_of_day = tod

    # --- Setting ---
    attrs.setting = _find_matches(lower, SETTING_MAP)

    # --- Relationship type ---
    if not attrs.relationship_type:
        rel = _find_first(lower, RELATIONSHIP_MAP)
        if rel:
            attrs.relationship_type = rel

    # --- Ending ---
    ending = _find_first(lower, ENDING_MAP)
    if ending:
        attrs.ending = ending

    # --- Creativity ---
    creativity = _find_first(lower, CREATIVITY_MAP)
    if creativity:
        attrs.creativity = creativity

    # --- Include / avoid words ---
    attrs.include_words, attrs.avoid_words = _extract_include_avoid(prompt)

    # --- Flow / rap flow ---
    if re.search(r"double time|fast flow|rapid", lower):
        attrs.flow = "fast"
    elif re.search(r"slow flow|slow rap", lower):
        attrs.flow = "slow"
    elif re.search(r"triplet", lower):
        attrs.flow = "triplets"

    return attrs
