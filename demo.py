"""End-to-end demo: text -> syllables -> phonetics -> rhythm -> MIDI -> real audio."""

import sys
from pathlib import Path

from word2rhythm.midi_builder import build_midi
from word2rhythm.player import play_midi_file
from word2rhythm.rhythm import map_to_rhythm

SOUNDFONT_PATH = Path(__file__).resolve().parent / "FluidR3_GM.sf2"


def main():
    text = sys.argv[1] if len(sys.argv) > 1 else "pa pa pa"
    print(f"Input: {text!r}")

    events = map_to_rhythm(text)
    for event in events:
        print(f"  {event.source_syllable!r}: instrument={event.instrument} "
              f"velocity={event.velocity} beat={event.beat}")

    midi_file = build_midi(events)
    print(f"Playing {len(events)} hits through FluidSynth...")
    play_midi_file(midi_file, str(SOUNDFONT_PATH))
    print("Done.")


if __name__ == "__main__":
    main()
