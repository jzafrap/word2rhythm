import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from word2rhythm.phonetics import analyze_text, analyze_word

failures = []


def check(label, condition):
    status = "OK" if condition else "FAIL"
    print(f"[{status}] {label}")
    if not condition:
        failures.append(label)


def run():
    # Guiding example: "pa pa pa" -> 3 plosive, open, stressed beats; 2 repeats.
    pa_pa_pa = analyze_text("pa pa pa")
    check("'pa pa pa' -> 3 syllables", len(pa_pa_pa) == 3)
    check("all beats are plosive", all(s.articulation == "plosive" for s in pa_pa_pa))
    check("all beats fully open (a)", all(s.openness == 5 for s in pa_pa_pa))
    check("all beats stressed (content monosyllable)", all(s.is_stressed for s in pa_pa_pa))
    check("first beat is not a repeat", pa_pa_pa[0].is_repeat is False)
    check("2nd and 3rd beats are repeats", pa_pa_pa[1].is_repeat and pa_pa_pa[2].is_repeat)

    # "casa" -> llana (stress on penultimate: CA-sa)
    casa = analyze_word("casa")
    check("'casa' stress on 1st syllable (llana)", casa[0].is_stressed and not casa[1].is_stressed)

    # "reloj" -> aguda (stress on last: re-LOJ), ends in consonant != n/s
    reloj = analyze_word("reloj")
    check("'reloj' stress on last syllable (aguda)", not reloj[0].is_stressed and reloj[1].is_stressed)

    # "música" -> esdrújula, explicit tilde on first syllable
    musica = analyze_word("música")
    check("'música' stress on 1st syllable (tilde)", musica[0].is_stressed)
    check("'música' has 3 syllables", len(musica) == 3)

    # Atonic monosyllable function word: no forced stress
    de = analyze_word("de")
    check("'de' (atonic function word) not stressed", not de[0].is_stressed)

    # Articulation contrast: plosive vs fricative vs nasal onset
    check("'casa' 1st syllable ('ca') is plosive", casa[0].articulation == "plosive")
    check("'casa' 2nd syllable ('sa') is fricative", casa[1].articulation == "fricative")

    # c/g context-sensitivity: hard/plosive before a/o/u, soft/fricative before e/i
    cielo = analyze_word("cielo")
    check("'cielo' 1st syllable ('cie') is fricative (c+front vowel)", cielo[0].articulation == "fricative")
    gato = analyze_word("gato")
    check("'gato' 1st syllable ('ga') is plosive (g+a)", gato[0].articulation == "plosive")
    gente = analyze_word("gente")
    check("'gente' 1st syllable ('gen') is fricative (g+front vowel)", gente[0].articulation == "fricative")
    crema = analyze_word("crema")
    check("'crema' 1st syllable ('cre') is plosive (cr cluster stays hard)", crema[0].articulation == "plosive")
    mama = analyze_word("mama")
    check("'mama' onsets are nasal", all(s.articulation == "nasal" for s in mama))

    # Openness contrast: 'a' (open) vs 'i'/'u' (closed)
    piso = analyze_word("piso")
    check("'piso' 1st syllable ('pi') is closed (i)", piso[0].openness == 2)
    check("'piso' 2nd syllable ('so') is mid-open (o)", piso[1].openness == 4)

    if failures:
        print(f"\n{len(failures)} FAILURE(S): {failures}")
        sys.exit(1)
    print("\nAll phonetic analysis cases passed.")


if __name__ == "__main__":
    run()
