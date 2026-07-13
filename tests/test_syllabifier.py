import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from word2rhythm.syllabifier import syllabify

CASES = [
    ("pa", ["pa"]),
    ("casa", ["ca", "sa"]),
    ("chico", ["chi", "co"]),
    ("pizarra", ["pi", "za", "rra"]),
    ("guitarra", ["gui", "ta", "rra"]),
    ("hola", ["ho", "la"]),
    ("aire", ["ai", "re"]),
    ("ciudad", ["ciu", "dad"]),
    ("día", ["dí", "a"]),
    ("caos", ["ca", "os"]),
    ("libro", ["li", "bro"]),
    ("copla", ["co", "pla"]),
    ("antes", ["an", "tes"]),
    ("campo", ["cam", "po"]),
    ("transporte", ["trans", "por", "te"]),
]

KNOWN_LIMITATIONS = [
    # -uir verbs: stressed on "i" -> hiatus by RAE convention, not a plain
    # weak+weak diphthong. Documented gap, not fixed in this basic version.
    ("construir", ["cons", "tru", "ir"]),
]


def run():
    failures = []
    for word, expected in CASES:
        result = syllabify(word)
        status = "OK" if result == expected else "FAIL"
        if result != expected:
            failures.append((word, expected, result))
        print(f"[{status}] {word}: {'-'.join(result)} (expected {'-'.join(expected)})")

    print("\n-- known limitations (expected to diverge) --")
    for word, expected in KNOWN_LIMITATIONS:
        result = syllabify(word)
        match = "matches" if result == expected else "diverges (expected)"
        print(f"[{match}] {word}: {'-'.join(result)} (RAE: {'-'.join(expected)})")

    print("\n-- guiding example: 'pa pa pa' --")
    syllables = [s for word in "pa pa pa".split() for s in syllabify(word)]
    print(f"syllables: {syllables} -> {len(syllables)} beats")

    if failures:
        print(f"\n{len(failures)} FAILURE(S):")
        for word, expected, result in failures:
            print(f"  {word}: got {result}, expected {expected}")
        sys.exit(1)
    print("\nAll core cases passed.")


if __name__ == "__main__":
    run()
