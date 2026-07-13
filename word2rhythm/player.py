"""Audio playback: renders a mido MidiFile through FluidSynth + a GM SoundFont.

mido.MidiFile.play() yields channel messages already paced in real time
(it sleeps internally based on delta-times and tempo), so we just forward
each note_on/note_off to FluidSynth as it arrives.
"""

import time

import fluidsynth

DRUM_CHANNEL = 9
DRUM_BANK = 128
DRUM_PRESET = 0  # Standard Kit
DEFAULT_GAIN = 2.0  # FluidSynth's default (0.2) is too quiet for bass-heavy hits like kick


class RhythmPlayer:
    """Keeps FluidSynth and the SoundFont loaded across multiple play() calls.

    Reloading a ~150MB SoundFont on every phrase would be wasteful in an
    interactive loop; this class loads it once and reuses the synth.
    """

    def __init__(self, soundfont_path, driver="dsound", gain=DEFAULT_GAIN):
        self.fs = fluidsynth.Synth()
        self.fs.setting("synth.gain", gain)
        self.fs.start(driver=driver)
        sfid = self.fs.sfload(soundfont_path)
        self.fs.program_select(DRUM_CHANNEL, sfid, DRUM_BANK, DRUM_PRESET)

    def play(self, midi_file):
        """Play a mido.MidiFile in real time through the already-loaded synth."""
        for msg in midi_file.play():
            if msg.type == "note_on":
                self.fs.noteon(msg.channel, msg.note, msg.velocity)
            elif msg.type == "note_off":
                self.fs.noteoff(msg.channel, msg.note)
        time.sleep(0.5)  # let the last hit's release tail ring out

    def close(self):
        self.fs.delete()


def play_midi_file(midi_file, soundfont_path, driver="dsound"):
    """One-shot playback: load, play, and tear down a synth for a single MidiFile."""
    player = RhythmPlayer(soundfont_path, driver=driver)
    try:
        player.play(midi_file)
    finally:
        player.close()
