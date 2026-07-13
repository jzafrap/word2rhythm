"""Phonetic analysis per syllable: articulation, vowel openness, and stress.

Feeds the rhythmic mapping step with the acoustic properties CONTEXT.md
calls for: sonoridad (openness), tipo de consonante/vocal (articulation),
acento (stress), and repetición (flagged across the syllable stream).
"""

from dataclasses import dataclass

from word2rhythm.syllabifier import is_vowel, syllabify

ACCENTED_VOWELS = set("áéíóú")

PLOSIVES = set("ptbdkgqc")
NASALS = set("mnñ")
LIQUIDS = set("lr")
FRICATIVES = set("fszjv")
FRONT_VOWELS = set("eéií")

VOWEL_OPENNESS = {
    "a": 5, "á": 5,
    "e": 4, "é": 4,
    "o": 4, "ó": 4,
    "i": 2, "í": 2,
    "u": 2, "ú": 2,
    "ü": 2,
}

# Common unstressed function-word monosyllables (approximate, not exhaustive):
# a lone-syllable content word ("pa", "sol") is stressed by default, these aren't.
ATONIC_MONOSYLLABLES = {
    "de", "el", "la", "lo", "le", "les", "se", "su", "sus",
    "mi", "mis", "tu", "tus", "y", "o", "ni", "que", "si",
}


@dataclass
class SyllablePhonetics:
    text: str
    onset: str
    nucleus: str
    coda: str
    articulation: str
    openness: int
    is_stressed: bool
    is_repeat: bool = False


def split_syllable(syllable):
    """Split a syllable into (onset, nucleus, coda) consonant/vowel/consonant parts."""
    i = 0
    while i < len(syllable) and not is_vowel(syllable[i]):
        i += 1
    onset = syllable[:i]
    j = i
    while j < len(syllable) and is_vowel(syllable[j]):
        j += 1
    nucleus = syllable[i:j]
    coda = syllable[j:]
    return onset, nucleus, coda


def classify_articulation(onset, nucleus=""):
    """Classify a syllable onset by its dominant articulation (percussive attack type).

    "c" and "g" are context-sensitive in Spanish: hard/plosive before a/o/u
    ("casa", "gato"), soft/fricative before e/i ("cielo", "gente"). Clusters
    like "cr", "gl" stay plosive regardless, since the vowel never follows
    the c/g directly there.
    """
    original_lower = onset.lower()
    if original_lower == "ch":
        return "affricate"
    lower = original_lower.replace("h", "")
    if not lower:
        return "vowel-initial"
    first_nucleus_vowel = nucleus[0].lower() if nucleus else ""
    if lower in ("c", "g") and first_nucleus_vowel in FRONT_VOWELS:
        return "fricative"
    if any(c in PLOSIVES for c in lower):
        return "plosive"
    if any(c in FRICATIVES for c in lower):
        return "fricative"
    if any(c in LIQUIDS for c in lower):
        return "liquid"
    if any(c in NASALS for c in lower):
        return "nasal"
    return "other"


def nucleus_openness(nucleus):
    """Highest openness value among the nucleus vowels (diphthong peak)."""
    if not nucleus:
        return 3
    return max(VOWEL_OPENNESS.get(c.lower(), 3) for c in nucleus)


def find_stressed_index(word, syllables):
    """Index of the stressed syllable, per explicit accent or default Spanish stress rules."""
    if not syllables:
        return -1
    if len(syllables) == 1:
        return 0
    for idx, syl in enumerate(syllables):
        if any(c in ACCENTED_VOWELS for c in syl.lower()):
            return idx
    last_char = word[-1].lower()
    if last_char in "ns" or is_vowel(last_char):
        return len(syllables) - 2  # llana/grave
    return len(syllables) - 1  # aguda


def analyze_word(word):
    """Return SyllablePhonetics for every syllable in `word` (repetition flags unset)."""
    syllables = syllabify(word)
    stressed_idx = find_stressed_index(word, syllables)

    if len(syllables) == 1 and word.lower() in ATONIC_MONOSYLLABLES:
        stressed_idx = -1

    result = []
    for idx, syl in enumerate(syllables):
        onset, nucleus, coda = split_syllable(syl)
        result.append(
            SyllablePhonetics(
                text=syl,
                onset=onset,
                nucleus=nucleus,
                coda=coda,
                articulation=classify_articulation(onset, nucleus),
                openness=nucleus_openness(nucleus),
                is_stressed=(idx == stressed_idx),
            )
        )
    return result


def analyze_text(text):
    """Analyze a phrase: flattens every word's syllables and flags immediate repeats."""
    words = text.lower().split()
    all_syllables = []
    for word in words:
        all_syllables.extend(analyze_word(word))

    for idx in range(1, len(all_syllables)):
        if all_syllables[idx].text == all_syllables[idx - 1].text:
            all_syllables[idx].is_repeat = True

    return all_syllables
