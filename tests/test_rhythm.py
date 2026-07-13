import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from word2rhythm.rhythm import (
    CLOSED_HIHAT,
    HI_MID_TOM,
    KICK,
    LOW_TOM,
    SNARE,
    map_to_rhythm,
)

failures = []


def check(label, condition):
    status = "OK" if condition else "FAIL"
    print(f"[{status}] {label}")
    if not condition:
        failures.append(label)


def run():
    # Guiding example: "pa pa pa" -> 3 evenly spaced kick hits, same loud velocity.
    events = map_to_rhythm("pa pa pa")
    check("'pa pa pa' -> 3 events", len(events) == 3)
    check("all events use KICK (plosive)", all(e.instrument == KICK for e in events))
    check("beats are evenly spaced (0, 1, 2)", [e.beat for e in events] == [0.0, 1.0, 2.0])
    check("all velocities equal (same phonetics)", len({e.velocity for e in events}) == 1)
    check("velocity is loud (open + stressed)", events[0].velocity > 100)

    # Articulation -> instrument mapping sanity check across one word.
    casa_events = map_to_rhythm("casa")
    check("'casa' 1st hit is KICK (plosive 'ca')", casa_events[0].instrument == KICK)
    check("'casa' 2nd hit is HIHAT (fricative 'sa')", casa_events[1].instrument == CLOSED_HIHAT)

    # Stress contrast: stressed syllable louder than unstressed one in the same word.
    check("stressed 'ca' louder than unstressed 'sa'", casa_events[0].velocity > casa_events[1].velocity)

    # Nasal onset -> distinct instrument from plosive/fricative.
    mama_events = map_to_rhythm("mama")
    check("'mama' hits use HI_MID_TOM (nasal)", all(e.instrument == HI_MID_TOM for e in mama_events))

    # Liquid onset -> LOW_TOM.
    lala_events = map_to_rhythm("lala")
    check("'lala' hits use LOW_TOM (liquid)", all(e.instrument == LOW_TOM for e in lala_events))

    # Affricate onset -> SNARE.
    checo_events = map_to_rhythm("chocho")
    check("'chocho' hits use SNARE (affricate 'ch')", all(e.instrument == SNARE for e in checo_events))

    # Duration notation: hyphen-joined syllables share one beat (corcheas).
    pa_hyphen_events = map_to_rhythm("pa-pa")
    check("'pa-pa' -> 2 events", len(pa_hyphen_events) == 2)
    check("'pa-pa' beats within one shared beat (0, 0.5)", [e.beat for e in pa_hyphen_events] == [0.0, 0.5])
    check("'pa-pa' note durations are half of a plain syllable's", pa_hyphen_events[0].duration == 0.25)

    # Mixed notation: hyphenated group (1 beat) followed by a plain word (own beats).
    mixed_events = map_to_rhythm("pa-pa pa")
    check("'pa-pa pa' -> 3 events", len(mixed_events) == 3)
    check(
        "'pa-pa pa' beats: two corcheas then one negra (0, 0.5, 1.0)",
        [e.beat for e in mixed_events] == [0.0, 0.5, 1.0],
    )

    # Triplet: 3 hyphen-joined syllables share one beat, each a third.
    triplet_events = map_to_rhythm("pa-pa-pa")
    check("'pa-pa-pa' -> 3 events", len(triplet_events) == 3)
    check(
        "'pa-pa-pa' beats are evenly thirded",
        [round(e.beat, 6) for e in triplet_events] == [0.0, round(1 / 3, 6), round(2 / 3, 6)],
    )

    # A multi-syllable word inside a hyphen group still auto-syllabifies and
    # shares the same single beat across all of its syllables.
    word_in_group_events = map_to_rhythm("casa-pa")
    check("'casa-pa' -> 3 events (ca, sa, pa)", len(word_in_group_events) == 3)
    check(
        "'casa-pa' beats are evenly thirded",
        [round(e.beat, 6) for e in word_in_group_events] == [0.0, round(1 / 3, 6), round(2 / 3, 6)],
    )

    if failures:
        print(f"\n{len(failures)} FAILURE(S): {failures}")
        sys.exit(1)
    print("\nAll rhythm mapping cases passed.")


if __name__ == "__main__":
    run()
