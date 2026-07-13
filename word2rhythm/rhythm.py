"""Rhythmic mapping: turns per-syllable phonetics into percussion events.

Duration notation: whitespace-separated words default to one full beat per
syllable (negra/quarter note) — CONTEXT.md step 4's original fixed-tempo
mapping. Syllables joined by hyphens in the input (e.g. "pa-pa") share a
single beat, subdivided evenly among them (2 -> corcheas, 3 -> tresillo,
4 -> semicorcheas...), letting the caller express rhythmic subdivision
directly in the text. Instrument comes from articulation (percussive attack
type), velocity from vowel openness (sonoridad) plus stress accent. Actual
tempo/BPM and MIDI message construction happen in a later step (mido), not
here.
"""

from dataclasses import dataclass

from word2rhythm.phonetics import analyze_word

# General MIDI drum map (channel 10 note numbers)
KICK = 36
SNARE = 38
CLOSED_HIHAT = 42
LOW_TOM = 45
HI_MID_TOM = 48
RIDE = 51

ARTICULATION_TO_INSTRUMENT = {
    "plosive": KICK,
    "affricate": SNARE,
    "fricative": CLOSED_HIHAT,
    "liquid": LOW_TOM,
    "nasal": HI_MID_TOM,
    "vowel-initial": RIDE,
    "other": CLOSED_HIHAT,
}

MIN_VELOCITY, MAX_VELOCITY = 1, 127
OPENNESS_MIN, OPENNESS_MAX = 2, 5
BASE_VELOCITY_RANGE = (70, 110)
STRESS_BOOST = 15
UNSTRESSED_PENALTY = 10


@dataclass
class RhythmEvent:
    instrument: int
    velocity: int
    beat: float
    duration: float
    source_syllable: str


def compute_velocity(syllable):
    """Base velocity from vowel openness, boosted if stressed, softened if not."""
    low, high = BASE_VELOCITY_RANGE
    span = OPENNESS_MAX - OPENNESS_MIN
    ratio = (syllable.openness - OPENNESS_MIN) / span
    base = low + ratio * (high - low)
    velocity = base + STRESS_BOOST if syllable.is_stressed else base - UNSTRESSED_PENALTY
    return int(max(MIN_VELOCITY, min(MAX_VELOCITY, round(velocity))))


def tokenize_with_duration(text):
    """Split input into (SyllablePhonetics, duration_in_beats) pairs.

    A plain word (no hyphen) auto-syllabifies and gives each syllable its
    own full beat. A hyphen-joined group ("pa-pa", "ma-ri-po-sa") pools all
    of its syllables into a single shared beat, split evenly between them.
    """
    pairs = []
    for token in text.lower().split():
        if "-" in token:
            group_syllables = []
            for fragment in token.split("-"):
                if fragment:
                    group_syllables.extend(analyze_word(fragment))
            if not group_syllables:
                continue
            duration = 1.0 / len(group_syllables)
            for syl in group_syllables:
                pairs.append((syl, duration))
        else:
            for syl in analyze_word(token):
                pairs.append((syl, 1.0))

    for idx in range(1, len(pairs)):
        if pairs[idx][0].text == pairs[idx - 1][0].text:
            pairs[idx][0].is_repeat = True

    return pairs


def map_to_rhythm(text, note_duration_ratio=0.5):
    """Map every syllable in `text` to a percussion hit, honoring hyphen duration notation."""
    events = []
    beat = 0.0
    for syl, beat_span in tokenize_with_duration(text):
        events.append(
            RhythmEvent(
                instrument=ARTICULATION_TO_INSTRUMENT.get(syl.articulation, CLOSED_HIHAT),
                velocity=compute_velocity(syl),
                beat=beat,
                duration=beat_span * note_duration_ratio,
                source_syllable=syl.text,
            )
        )
        beat += beat_span
    return events
