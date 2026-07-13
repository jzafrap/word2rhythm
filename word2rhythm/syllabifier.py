"""Spanish syllabification using vowel-strength and consonant-cluster rules."""

VOWELS = "aeiouáéíóúü"
STRONG_VOWELS = set("aeoáéó")
WEAK_ACCENTED_VOWELS = set("íú")

INSEPARABLE_CLUSTERS = {
    "pl", "pr", "bl", "br", "cl", "cr", "gl", "gr", "fl", "fr", "tl", "tr", "dr",
}
DIGRAPHS = {"ch", "ll", "rr"}


def is_vowel(char):
    return char.lower() in VOWELS


def forms_diphthong(v1, v2):
    v1, v2 = v1.lower(), v2.lower()
    if v1 in WEAK_ACCENTED_VOWELS or v2 in WEAK_ACCENTED_VOWELS:
        return False
    if v1 in STRONG_VOWELS and v2 in STRONG_VOWELS:
        return False
    return True


def syllabify(word):
    """Split a Spanish word into syllables.

    Groups the word into vowel nuclei (respecting diphthongs/hiatus) and
    consonant clusters, then distributes each cluster between the syllable
    it closes and the one it opens.

    Known limitation: -uir verbs (construir, huir, fluir...) are stressed on
    the "i", which makes "ui" a hiatus by RAE convention even though it looks
    like a plain weak+weak diphthong from spelling alone. This function does
    not special-case that lexical exception.
    """
    if not word:
        return []

    chars = list(word)
    n = len(chars)
    i = 0
    clusters = []
    while i < n:
        if is_vowel(chars[i]):
            j = i + 1
            while j < n and is_vowel(chars[j]) and forms_diphthong(chars[j - 1], chars[j]):
                j += 1
            clusters.append(("V", "".join(chars[i:j])))
            i = j
        else:
            j = i + 1
            while j < n and not is_vowel(chars[j]):
                j += 1
            clusters.append(("C", "".join(chars[i:j])))
            i = j

    syllables = []
    pending_onset = ""
    for idx, (kind, text) in enumerate(clusters):
        if kind == "C":
            if idx == 0:
                pending_onset = text
            elif idx == len(clusters) - 1:
                syllables[-1] += text
            else:
                coda, onset = _split_consonants(text)
                syllables[-1] += coda
                pending_onset = onset
        else:
            syllables.append(pending_onset + text)
            pending_onset = ""

    return syllables


def _split_consonants(cluster):
    """Split an inter-vowel consonant cluster into (coda-for-previous, onset-for-next)."""
    lower = cluster.lower()

    if len(cluster) == 1:
        return "", cluster

    if len(cluster) == 2:
        if lower in DIGRAPHS or lower in INSEPARABLE_CLUSTERS:
            return "", cluster
        return cluster[0], cluster[1:]

    if lower[-2:] in INSEPARABLE_CLUSTERS:
        return cluster[:-2], cluster[-2:]
    return cluster[:-1], cluster[-1]
