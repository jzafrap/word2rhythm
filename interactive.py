"""Interactive REPL: type a phrase, hear its rhythm, repeat until you quit."""

from pathlib import Path

from word2rhythm.midi_builder import build_midi
from word2rhythm.player import RhythmPlayer
from word2rhythm.rhythm import map_to_rhythm

SOUNDFONT_PATH = Path(__file__).resolve().parent / "FluidR3_GM.sf2"
EXIT_COMMANDS = {"salir", "exit", "quit", "q"}


def play_phrase(player, text):
    events = map_to_rhythm(text)
    for event in events:
        print(f"  {event.source_syllable!r}: instrument={event.instrument} "
              f"velocity={event.velocity} beat={event.beat}")
    player.play(build_midi(events))


def main():
    print("Word2Rhythm - modo interactivo")
    print(f"Escribe una frase y Enter para escucharla. Escribe '{'/'.join(sorted(EXIT_COMMANDS))}' para salir.\n")

    player = RhythmPlayer(str(SOUNDFONT_PATH))
    try:
        while True:
            try:
                text = input("> ").strip()
            except EOFError:
                break

            if not text:
                continue
            if text.lower() in EXIT_COMMANDS:
                break

            play_phrase(player, text)
    except KeyboardInterrupt:
        print()
    finally:
        player.close()

    print("Hasta luego.")


if __name__ == "__main__":
    main()
