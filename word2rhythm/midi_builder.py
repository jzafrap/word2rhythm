"""MIDI sequence construction: turns rhythm events into a mido MidiFile.

Percussion goes on channel 9 (0-indexed), the General MIDI channel 10
reserved for drum kits — no program_change needed for a GM-compliant
SoundFont.
"""

import mido

DRUM_CHANNEL = 9
DEFAULT_BPM = 120
DEFAULT_TICKS_PER_BEAT = 480


def build_midi(events, bpm=DEFAULT_BPM, ticks_per_beat=DEFAULT_TICKS_PER_BEAT):
    """Build a single-track MidiFile from a list of RhythmEvent (word2rhythm.rhythm)."""
    midi_file = mido.MidiFile(ticks_per_beat=ticks_per_beat)
    track = mido.MidiTrack()
    midi_file.tracks.append(track)

    track.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm), time=0))

    timed_messages = []
    for event in events:
        on_tick = round(event.beat * ticks_per_beat)
        off_tick = round((event.beat + event.duration) * ticks_per_beat)
        timed_messages.append((on_tick, mido.Message(
            "note_on", note=event.instrument, velocity=event.velocity, channel=DRUM_CHANNEL,
        )))
        timed_messages.append((off_tick, mido.Message(
            "note_off", note=event.instrument, velocity=0, channel=DRUM_CHANNEL,
        )))

    # note_off before note_on when ticks tie, so overlapping hits don't cut a new note short.
    timed_messages.sort(key=lambda pair: (pair[0], pair[1].type != "note_off"))

    last_tick = 0
    for tick, message in timed_messages:
        message.time = tick - last_tick
        track.append(message)
        last_tick = tick

    track.append(mido.MetaMessage("end_of_track", time=0))
    return midi_file


def save_midi(events, path, bpm=DEFAULT_BPM, ticks_per_beat=DEFAULT_TICKS_PER_BEAT):
    """Build and write a .mid file, returning the path."""
    build_midi(events, bpm=bpm, ticks_per_beat=ticks_per_beat).save(path)
    return path
