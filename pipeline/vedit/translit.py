"""Devanagari -> casual Roman Hinglish (how people actually type: 'kya', 'nahi', 'bhai').

Not academic ISO-15919; tuned for captions. Drops the inherent 'a' at word end
and in common schwa-deletion spots ("karta" not "karata").
"""
import re

VOWELS = {"अ": "a", "आ": "aa", "इ": "i", "ई": "ee", "उ": "u", "ऊ": "oo", "ऋ": "ri",
          "ए": "e", "ऐ": "ai", "ओ": "o", "औ": "au", "ऑ": "o", "ॲ": "e"}
MATRAS = {"ा": "a", "ि": "i", "ी": "i", "ु": "u", "ू": "u", "ृ": "ri", "े": "e", "ै": "ai",
          "ो": "o", "ौ": "au", "ॉ": "o", "ॅ": "e"}
CONS = {"क": "k", "ख": "kh", "ग": "g", "घ": "gh", "ङ": "n", "च": "ch", "छ": "chh", "ज": "j",
        "झ": "jh", "ञ": "n", "ट": "t", "ठ": "th", "ड": "d", "ढ": "dh", "ण": "n", "त": "t",
        "थ": "th", "द": "d", "ध": "dh", "न": "n", "प": "p", "फ": "ph", "ब": "b", "भ": "bh",
        "म": "m", "य": "y", "र": "r", "ल": "l", "व": "v", "श": "sh", "ष": "sh", "स": "s",
        "ह": "h", "क़": "q", "ख़": "kh", "ग़": "g", "ज़": "z", "ड़": "d", "ढ़": "rh", "फ़": "f",
        "य़": "y", "ळ": "l"}
NUKTA, VIRAMA = "़", "्"
SIGNS = {"ं": "n", "ँ": "n", "ः": "h"}
DIGITS = dict(zip("०१२३४५६७८९", "0123456789"))
PUNCT = {"।": ".", "॥": "."}

COMMON = {"है": "hai", "हैं": "hain", "नहीं": "nahi", "मैं": "main", "में": "mein", "हूँ": "hoon",
          "हूं": "hoon", "क्या": "kya", "यह": "yeh", "वह": "voh", "और": "aur", "भी": "bhi",
          "तो": "toh", "हम": "hum", "तुम": "tum", "आप": "aap", "कि": "ki", "की": "ki",
          "के": "ke", "का": "ka", "को": "ko", "से": "se", "पे": "pe", "पर": "par", "यार": "yaar",
          "भाई": "bhai", "बहुत": "bahut", "अच्छा": "accha", "क्यों": "kyun", "कैसे": "kaise",
          "ऐसा": "aisa", "वैसा": "vaisa", "मतलब": "matlab", "सच": "sach", "चलो": "chalo",
          "आज": "aaj", "कल": "kal", "अब": "ab", "सब": "sab", "कुछ": "kuch", "एक": "ek"}


def has_devanagari(s):
    return bool(re.search(r"[ऀ-ॿ]", s))


def _word(w):
    if w in COMMON:
        return COMMON[w]
    out = []           # list of (text, is_consonant_with_inherent_a)
    chars = list(w)
    i = 0
    while i < len(chars):
        c = chars[i]
        if i + 1 < len(chars) and chars[i + 1] == NUKTA and (c + NUKTA) in CONS:
            c = c + NUKTA
            i += 1
        if c in CONS:
            nxt = chars[i + 1] if i + 1 < len(chars) else ""
            if nxt == VIRAMA:
                out.append([CONS[c], False]); i += 2; continue
            if nxt in MATRAS:
                out.append([CONS[c] + MATRAS[nxt], False]); i += 2; continue
            out.append([CONS[c], True])          # inherent 'a', decided later
        elif c in VOWELS:
            out.append([VOWELS[c], False])
        elif c in MATRAS:
            out.append([MATRAS[c], False])
        elif c in SIGNS:
            out.append([SIGNS[c], False])
        elif c in DIGITS:
            out.append([DIGITS[c], False])
        elif c in PUNCT:
            out.append([PUNCT[c], False])
        elif c in (NUKTA, VIRAMA, "‍", "‌"):
            pass
        else:
            out.append([c, False])
        i += 1
    # schwa deletion: drop final inherent a; drop medial a in C a C V patterns
    n = len(out)
    res = []
    for k, (t, inh) in enumerate(out):
        if inh:
            last = k == n - 1
            medial_drop = (0 < k < n - 1 and k + 1 < n and not out[k + 1][1]
                           and k >= 1 and out[k - 1][0][-1:] in "aeiou")
            if not last and not medial_drop:
                t += "a"
        res.append(t)
    return "".join(res)


def to_roman(text):
    return re.sub(r"[ऀ-ॿ]+", lambda m: _word(m.group(0)), text)
