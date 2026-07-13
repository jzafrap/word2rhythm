import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import mido

from word2rhythm.midi_builder import DRUM_CHANNEL, build_midi, save_midi
from word2rhythm.rhythm import KICK, map_to_rhythm

failures = []


def check(label, condition):
    status = "OK" if condition else "FAIL"
    print(f"[{status}] {label}")
    if not condition:
        failures.append(label)


def run():
    events = map_to_rhythm("pa pa pa")
    midi_file = build_midi(events, bpm=120, ticks_per_beat=480)
    track = midi_file.tracks[0]

    note_ons = [m for m in track if m.type == "note_on"]
    note_offs = [m for m in track if m.type == "note_off"]

    check("3 note_on messages", len(note_ons) == 3)
    check("3 note_off messages", len(note_offs) == 3)
    check("all note_on use KICK note number", all(m.note == KICK for m in note_ons))
    check("all note_on on drum channel", all(m.channel == DRUM_CHANNEL for m in note_ons))
    check(
        "note_on velocities match events",
        [m.velocity for m in note_ons] == [e.velocity for e in events],
    )

    abs_tick = 0
    on_ticks = []
    for msg in track:
        abs_tick += msg.time
        if msg.type == "note_on":
            on_ticks.append(abs_tick)
    check("note_on ticks one beat apart (480 ticks)", on_ticks == [0, 480, 960])

    tempo_meta = [m for m in track if m.type == "set_tempo"]
    check("tempo meta message present", len(tempo_meta) == 1)
    check("tempo matches 120 BPM", tempo_meta[0].tempo == mido.bpm2tempo(120))

    end_meta = [m for m in track if m.type == "end_of_track"]
    check("end_of_track present exactly once", len(end_meta) == 1)
    check("end_of_track is the last message", track[-1].type == "end_of_track")

    with tempfile.TemporaryDirectory() as tmp_dir:
        path = os.path.join(tmp_dir, "test_output.mid")
        save_midi(events, path)
        check("file was written to disk", os.path.exists(path))
        reloaded = mido.MidiFile(path)
        reloaded_note_ons = [m for m in reloaded.tracks[0] if m.type == "note_on"]
        check("saved+reloaded file has 3 note_on messages", len(reloaded_note_ons) == 3)

    if failures:
        print(f"\n{len(failures)} FAILURE(S): {failures}")
        sys.exit(1)
    print("\nAll MIDI construction cases passed.")


if __name__ == "__main__":
    run()
