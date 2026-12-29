import unicodedata

CYRILLIC_TO_LATIN = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "ђ": "dj", "е": "e", "ж": "z",
    "з": "z", "и": "i", "ј": "j", "к": "k", "л": "l", "љ": "lj", "м": "m", "н": "n",
    "њ": "nj", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "ћ": "c", "у": "u",
    "ф": "f", "х": "h", "ц": "c", "ч": "c", "џ": "dz", "ш": "s", "đ": "dj",
}

# Words OCM adds around a town name: "Novi Sad Municipality", "Градска општина Гроцка".
NOISE_WORDS = ("urban municipality", "municipality", "gradska opstina")

TOWN_ALIASES = {"belgrade": "beograd", "belgrad": "beograd", "new now": "novi sad"}

# Serbian postal codes 11000-11999 belong to the City of Belgrade.
BELGRADE_POSTCODE_PREFIX = "11"


def normalize_town(text):
    # 1. no spaces at the ends, lower case
    text = (text or "").strip().lower()
    # 2. Cyrillic to Latin (CYRILLIC_TO_LATIN)
    text = "".join(CYRILLIC_TO_LATIN.get(char, char) for char in text)
    # 3. no diacritics: unicodedata.normalize("NFKD", text) splits "č" into "c" + a mark you can drop
    text = "".join(
        char
        for char in unicodedata.normalize("NFKD", text)
        if not unicodedata.combining(char)
    )
    # 4. without NOISE_WORDS, single spaces
    for noise_word in sorted(NOISE_WORDS, key=len, reverse=True):
        text = text.replace(noise_word, " ")
    text = " ".join(text.split())
    # 5. TOWN_ALIASES
    return TOWN_ALIASES.get(text, text)


def town_from_address(address):
    address = address or {}
    town = normalize_town(address.get("Town"))
    if town:
        return town
    # many chargers have no town at all. When the text is missing, a postal code
    # that starts with BELGRADE_POSTCODE_PREFIX still tells us it is Belgrade.
    postcode = str(address.get("Postcode") or "").strip()
    if postcode.startswith(BELGRADE_POSTCODE_PREFIX):
        return normalize_town("beograd")
    return ""
