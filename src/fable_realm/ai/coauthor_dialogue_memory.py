"""Keep Concept dialogue preferences separate from the story."""
import hashlib
import re



def signature(line):
    words = re.findall(r"\w+", line.casefold())
    text = " ".join(words)
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    opening = " ".join(word for word in words if word not in ("coop", "cooper"))
    prefix = " ".join(opening.split()[:4])
    fragments = []
    opening_words = opening.split()[:18]
    for index in range(len(opening_words) - 2):
        phrase = " ".join(opening_words[index:index + 3])
        fragments.append(hashlib.sha256(phrase.encode("utf-8")).hexdigest()[:16])
    return [digest, hashlib.sha256(prefix.encode("utf-8")).hexdigest(),
            "coop" in words or "cooper" in words, fragments]


def fresh_line(line, recent):
    digest, prefix, address, fragments = signature(line)
    if any(digest == item[0] for item in recent):
        return False
    if any(prefix == item[1] for item in recent[-5:]):
        return False
    for item in recent[-5:]:
        if len(item) > 3 and len(fragments) >= 3:
            common = set(fragments).intersection(item[3])
            if len(common) >= 3 and len(common) * 2 >= len(fragments):
                return False
    return not (address and len(recent) >= 2 and all(item[2] for item in recent[-2:]))


def remember_line(line, recent):
    if line:
        recent.append(signature(line))
        del recent[:-12]


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    recent = []
    remember_line("One.", recent)
    print("Recent line eligible", fresh_line("One!", recent))
    assert not fresh_line("One!", recent)
