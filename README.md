# Word2Rhythm

Turn Spanish text into rhythm. A prototype that maps the phonetics of words —
syllables, vowel openness, consonant articulation, stress, repetition — into
a percussion pattern, then plays it as real audio.

Guiding example: the input `"pa pa pa"` produces 3 evenly spaced kick-drum
hits, one per repeated syllable.

## Status

Prototype / proof-of-concept phase. The goal is to validate whether a
phonetics-to-rhythm mapping sounds musically coherent before investing in a
more robust architecture.

## Pipeline

```
Input text
  -> Tokenization (words)
  -> Syllabification (Spanish syllable rules)
  -> Phonetic analysis (openness, articulation, stress, repetition)
  -> Rhythmic mapping (syllable -> instrument, velocity, duration)
  -> MIDI sequence construction (mido)
  -> Synthesis and playback (pyfluidsynth + a GM SoundFont)
```

Each stage is an isolated module under `word2rhythm/`:

| Module | Responsibility |
|---|---|
| `syllabifier.py` | Splits Spanish words into syllables (vowel strength, diphthong/hiatus, consonant clusters) |
| `phonetics.py` | Classifies each syllable: vowel openness, consonant articulation, stress, repetition |
| `rhythm.py` | Maps syllables to percussion events (instrument, velocity, beat position, duration) |
| `midi_builder.py` | Builds a real `mido.MidiFile` from those events |
| `player.py` | Plays a MIDI file in real time through FluidSynth |

## Setup

1. Create and activate a virtual environment, then install the Python dependencies:

   ```
   python -m venv venv
   venv\Scripts\activate
   pip install mido pyfluidsynth
   ```

2. Install the native FluidSynth library (the `pyfluidsynth` package is only
   a binding — it needs `libfluidsynth` installed separately). On Windows,
   from an **elevated** (Administrator) shell:

   ```
   choco install fluidsynth -y
   ```

3. Get a General MIDI SoundFont (`.sf2`) that includes a drum kit — for
   example `FluidR3_GM.sf2` — and place it at the project root. Soundfonts
   are large binaries and are not tracked in this repository (see
   `.gitignore`).

## Usage

Run a single phrase:

```
python demo.py "pa pa pa"
```

Or start an interactive loop — type a phrase, hear it, repeat until you quit:

```
python interactive.py
```

Type `salir`, `exit`, `quit`, or `q` (or press Ctrl+C) to leave the loop.

## Duration notation

By default every syllable is one quarter note (negra), each getting its own
beat — this is the original guiding-example behavior.

To express shorter notes, join syllables with a hyphen in the input text.
All syllables inside a hyphen-joined group share **one** beat, divided evenly
among them:

| Input | Result |
|---|---|
| `pa pa pa` | 3 quarter notes (negras), one beat apart |
| `pa-pa` | 2 eighth notes (corcheas) sharing one beat |
| `pa-pa-pa` | 3 notes sharing one beat (triplet) |
| `pa-pa pa` | two corcheas, then one negra |

A multi-syllable word inside a hyphen group still auto-syllabifies normally;
all of its resulting syllables join the shared beat (e.g. `casa-pa` gives 3
syllables — `ca`, `sa`, `pa` — evenly splitting one beat).

## Testing

Each module has a standalone validation script (assertions, not a test
framework, to keep the prototype lightweight):

```
python tests/test_syllabifier.py
python tests/test_phonetics.py
python tests/test_rhythm.py
python tests/test_midi_builder.py
```

## Known limitations

- **-uir verbs** (`construir`, `huir`, `fluir`...) are stressed on the "i",
  which RAE convention treats as hiato even without a written accent. The
  syllabifier does not special-case this lexical exception (e.g. it gives
  `cons-truir` instead of `cons-tru-ir`).
- The **atonic monosyllable list** (unstressed function words like `de`,
  `el`, `la`) is a small, approximate set — not exhaustive. Some common
  prepositions (e.g. `por`) are currently treated as stressed.
- The digraph **"ll"** is classified as a liquid articulation for simplicity;
  phonetically it's closer to a palatal approximant in most dialects
  (yeísmo).

## Prior art

- **TypeDrummer** (Kyle Stetz): maps each letter to one of 26 drum samples at
  a fixed 120bpm — letter-by-letter, no syllable or phonetic notion.
- **Orff-Schulwerk**: classic music pedagogy technique of using 1-2 syllable
  words to teach rhythm by clapping their syllabic pattern — confirms the
  pedagogical validity of syllable-to-pulse mapping.

This project's differentiator: real phonetic analysis (sonority, stress,
repetition) drives the instrument/hit mapping, instead of an arbitrary
letter-to-sound table.
