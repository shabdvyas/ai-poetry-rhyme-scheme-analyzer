"""AI Poetry Rhyme Scheme Analyzer - pure stdlib demo."""
import re
from dataclasses import dataclass

@dataclass
class LineInfo:
    text: str
    last_word: str
    rhyme_key: str
    syllables: int
    label: str = ""

def clean_word(word):
    return re.sub(r"[^a-z]", "", word.lower())

def rhyme_key(word):
    w = clean_word(word)
    w = re.sub(r"e$", "", w) if len(w) > 3 else w
    match = None
    for m in re.finditer(r"[aeiouy]+[^aeiouy]*$", w):
        match = m
    key = match.group(0) if match else w[-2:]
    key = key.replace("igh", "y").replace("ight", "ite")
    key = re.sub(r"(.)\1+", r"\1", key)
    return key

def count_syllables(word):
    w = clean_word(word)
    if not w: return 0
    groups = re.findall(r"[aeiouy]+", w)
    count = len(groups)
    if w.endswith("e") and count > 1 and not w.endswith(("le", "ee", "ye")):
        count -= 1
    return max(count, 1)

class RhymeAnalyzer:
    def analyze(self, poem):
        lines = [l.strip() for l in poem.strip().splitlines() if l.strip()]
        infos, key_to_label = [], {}
        next_label = ord("A")
        for line in lines:
            words = line.split()
            last = clean_word(words[-1]) if words else ""
            key = rhyme_key(last)
            if key not in key_to_label:
                key_to_label[key] = chr(next_label); next_label += 1
            syll = sum(count_syllables(w) for w in words)
            infos.append(LineInfo(line, last, key, syll, key_to_label[key]))
        return infos
    def scheme(self, infos):
        return "".join(i.label for i in infos)
    def detect_form(self, infos):
        s = self.scheme(infos)
        if len(infos) == 2 and s == "AA": return "Rhyming couplet"
        if len(infos) == 4 and s == "AABB": return "Couplet quatrain"
        if len(infos) == 4 and s == "ABAB": return "Alternate-rhyme quatrain"
        if len(infos) == 4 and s == "ABBA": return "Enclosed-rhyme quatrain"
        if len(infos) == 14: return "Sonnet (14 lines)"
        if len(set(s)) == len(s): return "Free verse / unrhymed"
        return f"Custom scheme ({s})"
    def meter_note(self, infos):
        counts = [i.syllables for i in infos]
        if max(counts) - min(counts) <= 1:
            return f"Very consistent meter (~{counts[0]} syllables/line)"
        return f"Varied line lengths ({min(counts)}-{max(counts)} syllables)"
    def report(self, poem):
        infos = self.analyze(poem)
        lines = ["=== AI Poetry Rhyme Scheme Analyzer ==="]
        for i in infos:
            lines.append(f"[{i.label}] ({i.syllables:2d} syl) {i.text}   "
                         f"-> '{i.last_word}' key='{i.rhyme_key}'")
        lines.append(f"Rhyme scheme: {self.scheme(infos)}")
        lines.append(f"Form: {self.detect_form(infos)}")
        lines.append(f"Meter: {self.meter_note(infos)}")
        return "\n".join(lines)

POEM = """
The sun climbs high into the sky
And paints the morning fields with light
The birds awake and start to fly
As shadows fade away from sight
"""

def main():
    print(RhymeAnalyzer().report(POEM))
    print()
    couplet = "I wandered lonely as a cloud today\nThat floats on high in a gentle way"
    print(RhymeAnalyzer().report(couplet))

if __name__ == "__main__":
    main()
